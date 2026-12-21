# Security Policy

## Reporting a Vulnerability

Please do not open a public GitHub issue for security vulnerabilities.
Report security concerns privately via GitHub Security Advisories on this repository or through the contact channel listed at https://dev-brain.ai-no-te.io/docs/security.

## Key Safety

- Never ship `ainsb_live_...` or `ainsb_test_...` API keys into browser bundles or client-side code.
- For browser boards, mint short-lived single-use embed tokens from your server via `POST /tracker/v1/embed/tokens` with explicit `origin`, `scopes`, and `project_ids`.
