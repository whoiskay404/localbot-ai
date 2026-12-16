---
name: bug-bounty
description: Plan, verify and report findings for authorised bug bounty programmes.
triggers: [bug bounty, bounty, hackerone, bugcrowd, intigriti, recon, subdomain, idor, bola, xss, csrf, ssrf, open redirect, business logic, submission, triage, program scope]
---
# Bug bounty hunting

## Expected inputs
- The programme policy and scope, pasted or saved as a note.
- What has been observed: requests, responses, screenshots, source excerpts.
- Test accounts available and the testing restrictions that apply.

If scope or authorisation is missing, ask for it before discussing any action against a target.
General technique explanations are fine without it.

## Workflow
1. **Scope.** List in-scope and out-of-scope assets, forbidden test types, rate limits and safe-harbour terms. Unlisted means out of scope.
2. **Asset analysis.** Group assets by function and trust level. Prefer the ones holding user data, money or privileged actions.
3. **Reconnaissance concepts.** Map endpoints, parameters, roles, state changes and third-party integrations. Note which activities are passive and which send traffic.
4. **Hypotheses.** Write each as "If X controls Y, then Z, because...". Areas to consider:
   authentication, session handling, object-level and function-level authorisation, business logic (ordering, replay, race, negative values), input validation, output encoding, SSRF, file handling, misconfiguration, API specifics (mass assignment, excessive data exposure).
5. **Verification.** Design the least invasive test that can disprove the hypothesis. Use only the tester's own accounts and data. Stop at proof; do not collect other people's data.
6. **False positive elimination.** Check: is the behaviour intended or documented? Does it need access the attacker would not have? Is the data actually sensitive? Does it reproduce from a clean session?
7. **Impact.** State who can do what to whom, and under which preconditions. Do not chain unproven steps.
8. **Report.** Use `knowledge/templates/vulnerability-report.md`.

## Output
A table of hypotheses (statement, evidence so far, next test, status: hypothesis / verified / false positive), followed by a report draft only for verified items.

## Quality requirements
- "Verified" requires reproduction steps and observed evidence supplied by the operator or a tool.
- Never invent responses, endpoints or CVE numbers.
- Severity includes its reasoning.
- Remediation addresses the root cause, not only the example payload.

## Limitations
The assistant cannot send requests to targets in this version and cannot confirm anything it has not been shown.
