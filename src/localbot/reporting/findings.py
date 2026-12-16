"""Finding model and Markdown report drafting."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Status(StrEnum):
    HYPOTHESIS = "hypothesis"
    VERIFIED = "verified"
    FALSE_POSITIVE = "false_positive"


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule_id: str
    title: str
    severity: Severity
    status: Status = Status.HYPOTHESIS
    file: str
    line: int = Field(ge=1)
    evidence: str = Field(min_length=1)
    root_cause: str
    impact: str
    remediation: str
    verification_notes: str = ""

    @model_validator(mode="after")
    def _verified_needs_proof(self) -> Finding:
        if self.status is Status.VERIFIED and not self.verification_notes.strip():
            raise ValueError("a verified finding requires verification_notes describing how it was proven")
        return self


def render_report(title: str, findings: list[Finding]) -> str:
    order = list(Severity)
    ranked = sorted(findings, key=lambda f: (-order.index(f.severity), f.file, f.line))
    verified = sum(f.status is Status.VERIFIED for f in findings)
    lines = [
        f"# {title}",
        "",
        "> Draft. A person must verify every item before it is submitted anywhere.",
        "",
        f"Findings: {len(findings)} ({verified} verified, {len(findings) - verified} unverified)",
        "",
    ]
    for number, f in enumerate(ranked, start=1):
        evidence = f.evidence.replace("```", "'''")
        lines += [
            f"## {number}. {f.title}",
            "",
            f"- Status: **{f.status.value}**",
            f"- Severity (preliminary): {f.severity.value}",
            f"- Location: `{f.file}:{f.line}`",
            f"- Rule: `{f.rule_id}`",
            "",
            "```", evidence, "```",
            "",
            f"**Root cause.** {f.root_cause}",
            "",
            f"**Potential impact.** {f.impact}",
            "",
            f"**Remediation.** {f.remediation}",
            "",
            f"**Verification.** {f.verification_notes or 'Not yet performed.'}",
            "",
        ]
    if not findings:
        lines.append("No findings from the checks that ran. This does not show the code is secure.")
    return "\n".join(lines).rstrip() + "\n"
