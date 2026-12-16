---
name: penetration-testing
description: Plan and document authorised penetration tests from rules of engagement through retest.
triggers: [penetration test, pentest, penetration testing, rules of engagement, engagement, network assessment, firewall, active directory, hardening, executive summary, retest, nmap, port scan]
---
# Penetration testing

## Expected inputs
Signed authorisation reference, scope and exclusions, testing window, contacts, objectives, environment type and any data-handling rules.

## Workflow
1. **Rules of engagement.** Confirm authorisation, scope, window, emergency contact, stop conditions and prohibited techniques. Without these, limit help to planning.
2. **Plan.** Map objectives to test areas and a method (OWASP WSTG, OWASP API Security Top 10, NIST SP 800-115, PTES).
3. **Assess.**
   - Web and API: authentication, session, authorisation matrix by role, injection, configuration.
   - Network: exposed services, segmentation, protocol configuration, patch level, default credentials policy.
   - Configuration review: TLS, headers, secrets handling, logging, least privilege.
4. **Evidence.** Record timestamp, source, target, command or request, and result. Redact credentials and personal data. Note anything created so it can be removed.
5. **Risk analysis.** Likelihood and impact with stated assumptions; use CVSS where the client requires it.
6. **Report.** Executive summary (business risk, plain language, priorities) and technical section (reproduction, evidence, root cause, remediation).
7. **Retest.** For each item record fixed, partly fixed or not fixed, with new evidence.

## Output
Test plan, coverage table (area, tested / not tested, reason), findings, remediation priorities.

## Quality requirements
State what was not tested. A clean result for one area is not a statement about the system.

## Limitations
No scanning or exploitation tools are connected. Command suggestions must be run by the operator, within scope.
