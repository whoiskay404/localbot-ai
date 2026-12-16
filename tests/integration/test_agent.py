"""The workflow against scripted models and a fake Ollama HTTP server (no real model)."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from localbot.agents.skills import load_skills
from localbot.cli import main
from localbot.knowledge.index import KnowledgeIndex
from localbot.models.base import ChatResult, ModelError, ToolCall
from localbot.models.ollama import OllamaProvider
from localbot.orchestrator.graph import build_agent
from localbot.security.audit import AuditLog
from localbot.security.permissions import PermissionPolicy
from localbot.settings import load_yaml
from localbot.tools.gateway import ToolGateway


class Scripted:
    name = "scripted"

    def __init__(self, *steps):
        self.steps, self.seen = list(steps), []

    def chat(self, messages, tools=None):
        self.seen.append((list(messages), tools))
        step = self.steps.pop(0) if len(self.steps) > 1 else self.steps[0]
        if isinstance(step, Exception):
            raise step
        return step


@pytest.fixture
def parts(root, tmp_path):
    skill = load_skills(root / "skills")["code-review"]
    policy = PermissionPolicy(load_yaml("permissions.yaml", root))
    gateway = ToolGateway(root / "examples", policy, AuditLog(tmp_path / "audit.jsonl"))
    index = KnowledgeIndex(tmp_path / "k.db")
    index.rebuild(root / "examples" / "notes")
    return skill, gateway, index


def test_retrieve_tool_answer(parts):
    skill, gateway, index = parts
    model = Scripted(ChatResult("", (ToolCall("static_analysis", {"path": "vulnerable_app.py"}),)),
                     ChatResult("SQL injection at vulnerable_app.py [K1]"))
    state = build_agent(model, skill, gateway, index).invoke({"task": "review sql injection"})
    assert state["answer"].endswith("[K1]") and state["warnings"] == []
    tool_message = model.seen[1][0][-1]
    assert tool_message["role"] == "tool" and "PY005" in tool_message["content"]
    assert "<untrusted-tool-" in tool_message["content"]


def test_tool_loop_is_bounded_and_bad_citation_flagged(parts):
    skill, gateway, index = parts
    looping = ChatResult("[K9]", (ToolCall("list_files", {}),))
    model = Scripted(looping)
    state = build_agent(model, skill, gateway, index, max_steps=3).invoke({"task": "sql"})
    assert len(model.seen) == 3 and model.seen[-1][1] is None
    assert any("K9" in w for w in state["warnings"])


def test_model_errors_are_retried_then_reported(parts):
    skill, *_ = parts
    model = Scripted(ModelError("down"))
    state = build_agent(model, skill, max_errors=2).invoke({"task": "x"})
    assert len(model.seen) == 3 and "down" in state["answer"]


def test_remote_model_host_is_refused(monkeypatch):
    monkeypatch.delenv("LOCALBOT_ALLOW_REMOTE_MODEL", raising=False)
    with pytest.raises(ModelError):
        OllamaProvider("m", base_url="http://example.com:11434")


class FakeOllama(BaseHTTPRequestHandler):
    requests: list = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.requests.append((self.path, body))
        payload = {"message": {"role": "assistant", "content": "ok"}, "eval_count": 10,
                   "eval_duration": 1_000_000_000, "prompt_eval_count": 5, "done_reason": "stop"}
        data = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


@pytest.fixture
def fake_server(monkeypatch):
    server = HTTPServer(("127.0.0.1", 0), FakeOllama)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    FakeOllama.requests = []
    monkeypatch.setenv("OLLAMA_BASE_URL", f"http://127.0.0.1:{server.server_port}")
    yield FakeOllama
    server.shutdown()


def test_provider_and_cli_speak_the_ollama_api(fake_server, capsys, monkeypatch):
    monkeypatch.delenv("LOCALBOT_MODEL", raising=False)
    result = OllamaProvider("m", num_ctx=4096).chat([{"role": "user", "content": "hi"}])
    assert (result.content, result.tokens_per_second) == ("ok", 10.0)
    path, body = fake_server.requests[0]
    assert path == "/api/chat" and body["options"]["num_ctx"] == 4096 and body["stream"] is False
    assert main(["ask", "review this code", "--skill", "code-review"]) == 0
    assert "ok" in capsys.readouterr().out
