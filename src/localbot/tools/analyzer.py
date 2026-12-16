"""A small AST-based checker for Python. It parses code and never executes it.

Every result is a hypothesis: there is no data-flow analysis, so a person (or a
later verification step) has to confirm that attacker input reaches the sink.
"""

from __future__ import annotations

import ast
import warnings
from pathlib import Path

from localbot.reporting.findings import Finding, Severity
from localbot.security.redaction import redact

_RULES: dict[str, tuple[str, Severity, str, str, str]] = {
    "PY001": ("Dynamic code execution", Severity.HIGH, "eval/exec runs a string as code.",
              "Arbitrary code execution if the input is attacker controlled.",
              "Use ast.literal_eval for literals, or an explicit dispatch table."),
    "PY002": ("Shell command execution", Severity.HIGH, "A shell interprets the command string.",
              "Command injection if any part of the string is untrusted.",
              "Pass an argument list with shell=False."),
    "PY003": ("Unsafe deserialisation", Severity.HIGH, "The loader can construct arbitrary objects.",
              "Code execution when loading untrusted data.",
              "Use yaml.safe_load, or JSON instead of pickle for untrusted input."),
    "PY004": ("TLS certificate verification disabled", Severity.MEDIUM, "verify=False skips certificate checks.",
              "Traffic can be intercepted or modified.",
              "Remove verify=False; configure a CA bundle if needed."),
    "PY005": ("SQL built from string formatting", Severity.HIGH, "Values are interpolated into the query text.",
              "SQL injection if a value is attacker controlled.",
              "Use parameterised queries."),
    "PY006": ("Hard-coded secret", Severity.MEDIUM, "A credential is stored in source code.",
              "Anyone with repository access obtains the credential.",
              "Load it from a secret store or environment variable and rotate it."),
    "PY007": ("Weak hash function", Severity.LOW, "MD5 and SHA-1 are not collision resistant.",
              "Unsafe for signatures, passwords or integrity checks.",
              "Use SHA-256 for integrity and a password KDF (argon2, scrypt) for passwords."),
}
_SECRET_NAMES = ("password", "passwd", "secret", "api_key", "apikey", "token")


def _dotted(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{_dotted(node.value)}.{node.attr}"
    return ""


def _is_built_string(node: ast.AST) -> bool:
    if isinstance(node, ast.JoinedStr):
        return any(isinstance(v, ast.FormattedValue) for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return not all(isinstance(n, ast.Constant) for n in (node.left, node.right))
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format"


def _call_rules(node: ast.Call) -> list[str]:
    name = _dotted(node.func)
    keywords = {k.arg: k.value for k in node.keywords if k.arg}
    found: list[str] = []
    if name in {"eval", "exec"} and node.args and not isinstance(node.args[0], ast.Constant):
        found.append("PY001")
    shell = keywords.get("shell")
    if name in {"os.system", "os.popen"} or (
        name.startswith("subprocess.") and isinstance(shell, ast.Constant) and shell.value is True
    ):
        found.append("PY002")
    if name in {"pickle.load", "pickle.loads"}:
        found.append("PY003")
    if name == "yaml.load":
        loader = keywords.get("Loader") or (node.args[1] if len(node.args) > 1 else None)
        if loader is None or "Safe" not in _dotted(loader):
            found.append("PY003")
    verify = keywords.get("verify")
    if isinstance(verify, ast.Constant) and verify.value is False:
        found.append("PY004")
    if name.endswith((".execute", ".executemany")) and node.args and _is_built_string(node.args[0]):
        found.append("PY005")
    if name in {"hashlib.md5", "hashlib.sha1"}:
        flag = keywords.get("usedforsecurity")
        if not (isinstance(flag, ast.Constant) and flag.value is False):
            found.append("PY007")
    return found


def analyze_source(source: str, filename: str) -> list[Finding]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(source, filename=filename)
    lines = source.split("\n")
    hits: list[tuple[str, int]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            hits += [(rule, node.lineno) for rule in _call_rules(node)]
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            value = node.value
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            literal = isinstance(value, ast.Constant) and isinstance(value.value, str) and len(value.value) >= 8
            if literal and any(s in _dotted(t).lower() for t in targets for s in _SECRET_NAMES):
                hits.append(("PY006", node.lineno))
    findings = []
    for rule, line in sorted(set(hits), key=lambda h: (h[1], h[0])):
        title, severity, cause, impact, fix = _RULES[rule]
        snippet = redact(lines[line - 1].strip()) or "(see source)"
        findings.append(Finding(rule_id=rule, title=title, severity=severity, file=filename, line=line,
                                evidence=snippet, root_cause=cause, impact=impact, remediation=fix))
    return findings


def analyze_path(path: Path, root: Path) -> tuple[list[Finding], list[str]]:
    """Analyse a file or directory. Returns (findings, files that could not be parsed)."""
    files = [path] if path.is_file() else sorted(path.rglob("*.py"))
    findings: list[Finding] = []
    errors: list[str] = []
    base = root.resolve()
    for file in files:
        relative_parts = file.relative_to(path).parts if path.is_dir() else ()
        if any(p.startswith(".") or p in {"node_modules", "venv", "__pycache__"} for p in relative_parts):
            continue
        if not file.resolve().is_relative_to(base):
            continue
        name = file.resolve().relative_to(base).as_posix()
        try:
            findings += analyze_source(file.read_text(encoding="utf-8"), name)
        except (SyntaxError, UnicodeDecodeError, ValueError, RecursionError) as exc:
            errors.append(f"{name}: {type(exc).__name__}")
    return findings, errors
