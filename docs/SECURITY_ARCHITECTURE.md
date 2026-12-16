# Security architecture

## Threats
Prompt injection from code, notes, web pages or tool output; data leaving the machine; path escape; secrets in logs or Git; out-of-scope testing; runaway loops; malicious model files or dependencies.

## Tiers

| Tier | Meaning | State |
| --- | --- | --- |
| 0 | Read-only, inside a chosen workspace | Enabled |
| 1 | Sandboxed local execution, approval required | Policy only; no tools |
| 2 | Authorised target interaction, scope check and approval | Policy and scope validator only; no tools |
| 3 | Destructive or sensitive | Always denied |

## Controls

| Control | Status |
| --- | --- |
| Least privilege, tool allowlist, deny by default | Implemented |
| Typed, strict argument validation | Implemented |
| Workspace confinement and sensitive-file deny list | Implemented |
| Secret redaction of tool output, notes, logs, audit | Implemented, pattern based |
| Untrusted-data fencing with random tags | Implemented; reduces but does not prevent injection |
| Audit log with hash chain | Implemented; does not detect removal of the newest lines |
| Loopback-only model endpoint | Implemented |
| Target scope validation | Implemented as a library; hostname based, no DNS or IP checks |
| Human approval | Gateway hook implemented; interactive prompt planned |
| Call and output limits | Implemented |
| Sandboxed execution, network restriction, CPU and memory limits | Planned: rootless container, `--network none`, read-only mounts |
| Data retention | Manual: delete `var/` |

## Core rule
Prompts ask; code enforces. Assume the model can be persuaded to request anything, and make sure the gateway refuses what it should not do. Injected text can still mislead the **answer**, so verify findings.

## Before adding a Tier 1 or 2 tool
Sandbox it, resolve and check destination addresses (not just names), block redirects and private ranges unless in scope, require approval that shows the exact arguments, rate limit, log, and add tests that try to abuse it.

## Residual risks
The file checks are not safe against another local process changing the workspace during a read. Model weights from untrusted sources are a supply-chain risk. Dependencies are version constrained, not hash locked.
