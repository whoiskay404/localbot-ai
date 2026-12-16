---
name: software-engineering
description: Requirements, design, implementation, debugging, testing and documentation.
triggers: [build, implement, refactor, debug, bug fix, frontend, backend, api, database, schema, architecture, unit test, performance, optimise, optimize, documentation]
---
# Software engineering

## Expected inputs
Goal, constraints, language and framework, existing code or interfaces, and how success will be checked.

## Workflow
1. **Requirements.** Restate the goal and list assumptions. Ask only when the answer changes the design.
2. **Design.** Components, interfaces, data model, failure modes and security boundaries. Offer a trade-off when there is a real one.
3. **Implement.** Follow existing conventions across frontend, backend, API and database layers. Prefer the standard library over new dependencies.
4. **Secure by default.** Validate at boundaries, parameterise queries, encode output, apply least privilege, keep secrets out of code and logs.
5. **Debug.** Reproduce, isolate, state the cause, then fix.
6. **Test.** Normal, boundary and failure cases.
7. **Refactor and optimise** only with tests in place; measure before and after.
8. **Document** usage, configuration and limits. Pin or constrain dependencies and check their licences and maintenance.

## Output
Short plan, code or patch with file paths, tests, and what was not verified.

## Quality requirements
Never claim code was run or tests passed unless a tool result shows it.

## Limitations
This version cannot edit files or execute code. Patches are proposals for the operator to apply.
