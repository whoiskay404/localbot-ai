---
name: code-review
description: Evidence-based security review of source code with file and line references.
triggers: [code review, review this code, security review, vulnerability in, source code, repository, static analysis, data flow, sql injection, deserialization, secret, dependency, patch, diff]
---
# Security code review

## Expected inputs
Source files or a workspace path, the framework, how the code is reached (entry points) and the trust boundaries.

## Workflow
1. **Understand.** Identify entry points, authentication, data stores and external calls. Read before judging.
2. **Static analysis.** Use `static_analysis` and `search_code` to find candidate sinks. A match is a lead, not a finding.
3. **Data flow.** For each sink, trace backwards to its source. Name every validation or encoding step on the path.
4. **Review areas.** Input validation; authentication; object and function level authorisation; injection (SQL, command, template, LDAP, XPath); XSS and output encoding; SSRF; path traversal; cryptography; secrets; dependencies; configuration; insecure design.
5. **Confirm or discard.** If the source is not attacker controlled, say so and downgrade.
6. **Patch.** Smallest change that removes the root cause, following the project's style.
7. **Regression test.** A test that fails before the patch and passes after it.

## Output
For every finding: title, status, severity, `path:line`, quoted evidence, root cause, impact, remediation, test.

## Quality requirements
- Every `path:line` must have been read through a tool or supplied by the operator.
- Unknown callers or configuration are listed as open questions.
- Never state that code is secure; state what was checked.

## Limitations
The built-in checker covers a few Python patterns and has no data-flow analysis. Dependency vulnerability lookup is not implemented.
