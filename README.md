# Project Mate SDKs

Official client SDKs, embed loader, and OpenAPI specification for **Project Mate** — a shared work list and board API where coding agents and teammates work from the same boards.

- **Docs & Quickstart:** https://dev-projectmate.ai-no-te.io/docs/tracker/quickstart
- **API Base URL:** `https://projects.ai-no-te.io/tracker/v1`
- **MCP Endpoint:** `https://projects.ai-no-te.io/tracker/v1/mcp`
- **Agent Reference (`llms.txt`):** https://projects.ai-no-te.io/llms.txt

## Packages

| Package | Directory | Registry | Install |
| --- | --- | --- | --- |
| `ains-project-mate` (TypeScript / JS) | [`ts/`](./ts) | npm | `npm install ains-project-mate` |
| `ains-project-mate` (Python 3.11+) | [`python/`](./python) | PyPI | `pip install ains-project-mate` |
| `ains-project-mate-embed` (Browser iframe SDK) | [`embed/`](./embed) | npm | `npm install ains-project-mate-embed` |

## What's included (v0.2.0)

- **Exclusive task assignment (`assign-next`)**: Priority-ordered claims with configurable leases (`lease_seconds` up to 24 hours), automatic stale grace periods, dependency filtering (`unblocked_only`), and `exclude_tags`.
- **Human review gates (`in_review`)**: Enable `require_review` on a workspace so agents submit finished work to `in_review` while people approve and move items to `done`.
- **Structured context & hand-offs**: Optimistic concurrency via `expected_version`, 24-hour `Idempotency-Key` retries, free conditional ETag polling (`304 Not Modified`), item `links` (up to 10 PR/spec/log URLs), hand-off notes, comments, and full audit history.
- **Signed outbound webhooks**: Up to 5 HTTPS webhooks per workspace with HMAC-SHA256 signatures (`X-ProjectMate-Signature: t=<unix>,v1=<hex>`), checked by `verifyWebhook` (TypeScript) and `verify_webhook` (Python).
- **Embeddable board (`ains-project-mate-embed`)**: Zero-dependency browser loader supporting board, list, item, dependency map, and active sessions views, live light/dark themes, English & Japanese locales, and per-token `scopes` + `project_ids` restrictions.

## OpenAPI Specification

The authoritative OpenAPI 3.1 specification lives in [`openapi/tracker.json`](./openapi/tracker.json) (also served without a key at <https://dev-projectmate.ai-no-te.io/docs/tracker/openapi.json>).

## Releasing & Automated Content

- **SDK publishing** uses the organization reusable workflow [`union-mate/.github/.github/workflows/publish-sdk.yml`](https://github.com/union-mate/.github) plus PyPI OIDC Trusted Publishing (`.github/workflows/publish.yml`). Tagging `v<version>` or running **Publish SDKs** builds, tests, verifies provenance, and publishes all three packages.
- **Automated developer tutorials** are configured under [`blog/`](./blog) (`product.json`, verified `facts/`, and `topics.json`) and run via the shared organization workflow [`union-mate/.github/.github/workflows/publish-articles.yml`](https://github.com/union-mate/.github) into [`union-mate/ains-blog-content`](https://github.com/union-mate/ains-blog-content).

## License

MIT — see [`LICENSE`](./LICENSE).
