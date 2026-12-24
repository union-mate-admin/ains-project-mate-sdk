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

## Use it from your coding agent

**Claude Code** asks for your key when you install, and keeps it in its credential store:

```
/plugin install project-mate --marketplace union-mate/ains-project-mate-sdk
```

**GitHub Copilot CLI** reads your key from an environment variable:

```bash
export PROJECT_MATE_API_KEY="your key"
copilot plugin marketplace add union-mate/ains-project-mate-sdk
copilot plugin install project-mate@ains-project-mate
```

Set `PROJECT_MATE_ACTOR` to give this agent its own name on the board, and `PROJECT_MATE_WORKSPACE` to choose a workspace.

**Any other MCP client:** `https://projects.ai-no-te.io/tracker/v1/mcp` with `Authorization: Bearer <your key>`. The entry in the official MCP registry is `io.github.union-mate/project-mate`.

Create a key at <https://dev-projectmate.ai-no-te.io>. A test key is free, but its board is cleared after 24 hours; use a live key for work you want to keep.

## What's included (v0.3.0)

- **Exclusive task assignment (`assign-next`)**: Priority-ordered claims with configurable leases (`lease_seconds` up to 24 hours), automatic stale grace periods, dependency filtering (`unblocked_only`), and `exclude_tags`.
- **Human review gates (`in_review`)**: Enable `require_review` on a workspace so agents submit finished work to `in_review` while people approve and move items to `done`.
- **Structured context & hand-offs**: Optimistic concurrency via `expected_version`, 24-hour `Idempotency-Key` retries, free conditional ETag polling (`304 Not Modified`), item `links` (up to 10 PR/spec/log URLs), hand-off notes, comments, and full audit history.
- **Signed outbound webhooks**: Up to 5 HTTPS webhooks per workspace with HMAC-SHA256 signatures (`X-ProjectMate-Signature: t=<unix>,v1=<hex>`), checked by `verifyWebhook` (TypeScript) and `verify_webhook` (Python).
- **Embeddable board (`ains-project-mate-embed`)**: Board, list, item, dependency map, and active sessions views for web pages and React, with your own look, wording and hidden actions, light/dark themes, English & Japanese, and per-token `scopes` + `project_ids` restrictions. See its [guide](./embed/README.md).

## OpenAPI Specification

The authoritative OpenAPI 3.1 specification lives in [`openapi/tracker.json`](./openapi/tracker.json) (also served without a key at <https://dev-projectmate.ai-no-te.io/docs/tracker/openapi.json>).

## Releasing & Automated Content

- **SDK publishing** uses the organization reusable workflow [`union-mate/.github/.github/workflows/publish-sdk.yml`](https://github.com/union-mate/.github) plus PyPI OIDC Trusted Publishing (`.github/workflows/publish.yml`). Tagging `v<version>` or running **Publish SDKs** builds, tests, verifies provenance, and publishes all three packages.
- **Automated developer tutorials** are configured under [`blog/`](./blog) (`product.json`, verified `facts/`, and `topics.json`) and run via the shared organization workflow [`union-mate/.github/.github/workflows/publish-articles.yml`](https://github.com/union-mate/.github) into [`union-mate/ains-blog-content`](https://github.com/union-mate/ains-blog-content).

## License

MIT (see [`LICENSE`](./LICENSE)), except [`embed/`](./embed): from version 1.0.0 that package is free to use but not open source (see [`embed/LICENSE`](./embed/LICENSE)). Its earlier versions stay under MIT.
