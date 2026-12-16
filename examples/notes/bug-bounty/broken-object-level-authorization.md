---
topic: Broken object level authorization (IDOR / BOLA)
source: Example note written for this repository
date: 2026-12-16
confidence: medium
---
# IDOR and BOLA

## Description
The server returns or changes an object chosen by a client-supplied identifier without checking that the caller may access it.

## Methodology
Create two test accounts you own. Request account B's object identifier while authenticated as account A. Repeat for read, update and delete.

## False positives
The object is intentionally public, or the response is an empty or generic body with status 200.

## Remediation
Check ownership on the server for every object access. Random identifiers are not an access control.
