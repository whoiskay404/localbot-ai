import json
import shutil
import subprocess
from datetime import date

import pytest

from localbot.security.audit import AuditLog
from localbot.security.permissions import PermissionPolicy
from localbot.security.redaction import redact
from localbot.security.scope import Scope
from localbot.settings import load_yaml
from localbot.tools.analyzer import analyze_path
from localbot.tools.gateway import ToolGateway


@pytest.fixture
def gateway(root, tmp_path):
    workspace = tmp_path / "ws"
    workspace.mkdir()
    (workspace / "a.py").write_text("password = 'correct-horse-battery'\n")
    (workspace / ".env").write_text("TOKEN=abc\n")
    (tmp_path / "outside.txt").write_text("outside-secret")
    (workspace / "link").symlink_to(tmp_path / "outside.txt")
    policy = PermissionPolicy(load_yaml("permissions.yaml", root))
    return ToolGateway(workspace, policy, AuditLog(tmp_path / "audit.jsonl"))


@pytest.mark.parametrize("path", ["../outside.txt", "/etc/passwd", ".env", "link"])
def test_reads_are_confined(gateway, path):
    result = gateway.call("read_file", {"path": path})
    assert not result.ok and "outside-secret" not in result.output


def test_listing_and_search_hide_secrets_and_escapes(gateway):
    assert gateway.call("list_files", {}).output == "a.py"
    assert gateway.call("search_code", {"text": "outside-secret"}).output == "no matches"


def test_output_is_redacted(gateway):
    assert "correct-horse" not in gateway.call("read_file", {"path": "a.py"}).output


@pytest.mark.parametrize("name", ["shell", "http_request", "run_tests", "made_up"])
def test_unlisted_or_higher_tier_tools_are_denied(gateway, name):
    assert gateway.call(name, {}).output.startswith("denied")


def test_arguments_are_strictly_typed(gateway):
    assert "invalid arguments" in gateway.call("read_file", {"path": "a.py", "max_lines": "10"}).output
    assert "invalid arguments" in gateway.call("read_file", {"path": "a.py", "extra": 1}).output


def test_tier_rules():
    policy = PermissionPolicy({"max_enabled_tier": 2, "tools": {
        "t1": {"tier": 1}, "t2": {"tier": 2}, "t3": {"tier": 3}}})
    assert policy.evaluate("t1").needs_approval
    assert not policy.evaluate("t2").allowed
    assert policy.evaluate("t2", in_scope=True).needs_approval
    assert not policy.evaluate("t3", in_scope=True).allowed


def test_scope():
    scope = Scope.from_mapping({"engagement": "e", "authorization_reference": "ref", "expires": "2030-01-01",
                                "in_scope": ["app.example.com", "*.dev.example.com"],
                                "out_of_scope": ["admin.dev.example.com"]})
    today = date(2029, 1, 1)
    assert scope.check("https://app.example.com/x", today)[0]
    assert scope.check("a.dev.example.com", today)[0]
    for bad in ["dev.example.com", "admin.dev.example.com", "app.example.com.evil.test",
                "https://app.example.com@evil.test", "https://user@app.example.com", "http://[bad"]:
        assert not scope.check(bad, today)[0], bad
    assert not scope.check("app.example.com", date(2031, 1, 1))[0]


def test_audit_chain_detects_tampering_and_redacts(tmp_path):
    log = AuditLog(tmp_path / "a.jsonl")
    log.record("one", value="ghp_" + "a" * 36)
    log.record("two", value="x")
    assert log.verify() and "ghp_" not in log.path.read_text()
    lines = log.path.read_text().splitlines()
    first = json.loads(lines[0])
    first["event"] = "changed"
    log.path.write_text("\n".join([json.dumps(first), lines[1]]) + "\n")
    assert not log.verify()


def test_redaction_patterns():
    samples = ["Authorization: Bearer abcdefghijklmnop1234", "postgres://u:p4ssw0rd@db/x",
               '"api_key": "abcd1234efgh"', "-----BEGIN RSA PRIVATE KEY-----\nMIIabc"]
    for sample in samples:
        assert "[REDACTED" in redact(sample), sample


def test_analyzer_never_executes_and_reports_parse_errors(tmp_path):
    (tmp_path / "boom.py").write_text("raise SystemExit('executed')\n")
    (tmp_path / "bad.py").write_text("def (:\n")
    findings, errors = analyze_path(tmp_path, tmp_path)
    assert findings == [] and errors == ["bad.py: SyntaxError"]


@pytest.mark.skipif(shutil.which("git") is None, reason="git not available")
def test_private_files_are_gitignored(root, tmp_path):
    shutil.copy(root / ".gitignore", tmp_path / ".gitignore")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)

    def ignored(path):
        return subprocess.run(["git", "check-ignore", "-q", "--no-index", path], cwd=tmp_path).returncode == 0

    for private in [".env", "config/scope.yaml", "knowledge/bug-bounty/client.md", "knowledge/new/x/y.pdf",
                    "knowledge/sources/dump.txt", "datasets/private/a.jsonl", "var/audit.jsonl"]:
        assert ignored(private), private
    for public in [".env.example", "knowledge/README.md", "knowledge/templates/research-note.md",
                   "knowledge/bug-bounty/README.md", "src/localbot/models/ollama.py"]:
        assert not ignored(public), public
