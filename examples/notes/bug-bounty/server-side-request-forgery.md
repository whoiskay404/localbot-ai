---
topic: Server-side request forgery
source: Example note written for this repository
date: 2026-12-16
confidence: medium
---
# SSRF

## Description
A server fetches a URL influenced by the user and can be made to reach internal services or cloud metadata endpoints.

## Preconditions
A feature such as webhooks, URL previews or document import that makes outbound requests.

## Remediation
Allowlist destinations, resolve and check the address before connecting, disable redirects and block link-local ranges.
