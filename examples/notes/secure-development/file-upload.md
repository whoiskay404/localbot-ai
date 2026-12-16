---
topic: File upload handling
source: Example note written for this repository
date: 2026-12-16
confidence: medium
---
# File uploads

## Description
Uploaded content can be executed, served as HTML, or written outside the intended directory.

## Remediation
Generate the stored filename on the server, store outside the web root, check content type and size, and serve downloads with a content-disposition attachment header.
