# Private knowledge base

Put your own Markdown notes in these folders, then run `localbot ingest`.

**Privacy:** `.gitignore` ignores every file here except READMEs and templates. `git add -f` overrides that, so never use it on this folder. Do not store client data in a README or template. Check `git status` before every push.

| Folder | Topics (create subfolders as you need them) |
| --- | --- |
| `bug-bounty/` | methodology, reconnaissance, web vulnerabilities, API vulnerabilities, XSS, SSRF, file uploads, business logic, vulnerability reports |
| `penetration-testing/` | methodology, network security, cloud security, security misconfigurations |
| `code-review/` | code review, SQL injection, authentication, authorisation |
| `secure-development/` | secure coding patterns and fixes |
| `sources/` | saved third-party material (see its README) |
| `templates/` | note and report templates; never indexed |

The top-level folder name is stored as the note's category.

## Writing notes that retrieve well
- One topic per note, with a specific title.
- Use headings; each section is retrieved and cited on its own.
- Write the terms you will search for, including synonyms (for example "IDOR" and "BOLA").
- Fill in `source`, `date` and `confidence`. Rewrite notes that turn out to be wrong rather than adding contradicting ones.
