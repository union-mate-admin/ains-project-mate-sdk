# Security Policy

## Reporting a Vulnerability

Please do not open a public GitHub issue for security vulnerabilities.
Report security concerns privately by email to contact@ai-no-te.io (the address in our [security.txt](https://dev-projectmate.ai-no-te.io/.well-known/security.txt)).

## Key Safety

- Never ship `ainsb_live_...` or `ainsb_test_...` API keys into browser bundles or client-side code.
- For browser boards, mint short-lived single-use embed tokens from your server via `POST /tracker/v1/embed/tokens` with explicit `origin`, `scopes`, and `project_ids`.
