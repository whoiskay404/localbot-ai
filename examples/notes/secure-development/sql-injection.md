---
topic: SQL injection
source: Example note written for this repository
date: 2026-12-16
confidence: high
---
# SQL injection

## Root cause
Query text is built by concatenating or formatting untrusted input.

## Remediation
Use parameterised queries. Identifiers such as column names cannot be parameters; map them through an allowlist.
