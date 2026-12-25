# ains-project-mate

**[Project Mate](https://dev-projectmate.ai-no-te.io/tracker) is a hosted task queue and board for apps that run agents.** There is nothing to host: agents claim the next task over REST, this SDK or MCP, no two get the same one, tasks can wait for other tasks, a person can approve finished work, and your customers watch the board inside your product. No seat fees: US$1 per 1,000 writes and US$0.05 per 1,000 reads, with a free test key. [Agent guide](https://projects.ai-no-te.io/llms.txt) · [Pricing](https://dev-projectmate.ai-no-te.io/docs/tracker/pricing) · [Status](https://dev-projectmate.ai-no-te.io/docs/tracker/status)

TypeScript client for the [Project Mate](https://dev-projectmate.ai-no-te.io/tracker) API: shared work lists, leases, hand-offs and embed tokens for apps that run agents.

- Runs on Node 18+, Deno, Bun and modern runtimes (keep API keys on your server).
- Request and response types are generated from Project Mate's OpenAPI specification.
- Automatic `Idempotency-Key` on writes, kept identical across retries on `429`, `5xx`, `409 in_progress` / `busy` and network errors.
- Conditional polling (`ETag` / `If-None-Match` -> `304 Not Modified`) for free unchanged polls on `listItems`.
- Typed errors including `VersionConflictError` (`currentVersion`), `AssignedConflictError` (`holder`, `leaseUntil`), `BalanceEmptyError` and `RateLimitError`.

## Install

```sh
npm install ains-project-mate
```

## Quickstart

```ts
import { ProjectMate, VersionConflictError } from "ains-project-mate";

const pm = new ProjectMate({
  apiKey: process.env.AINS_API_KEY!,
  workspace: "team-alpha",
  actor: "planner-1",
  actorKind: "agent",
  session: "run-01",
});

const { project } = await pm.createProject({ key: "APP", name: "Launch" });
const { item } = await pm.createItem({
  project_id: project!.key,
  title: "Write onboarding guide",
  priority: "high",
});

// Take the next unblocked item (skip items with unfinished linked_ids or excluded tags)
const taken = await pm.assignNext({
  filter: { project_id: "APP", unblocked_only: true, exclude_tags: ["needs-human"] },
});
if (taken?.item) {
  await pm.addComment(taken.item.id, { text: "Draft started." });
  try {
    await pm.updateItem(taken.item.id, {
      expected_version: taken.item.version,
      status: "in_review", // releases the lease when require_review is enabled (or use "done")
      links: [{ label: "PR #42", url: "https://github.com/example/app/pull/42" }],
    });
  } catch (err) {
    if (err instanceof VersionConflictError) {
      console.log("Stale version; current is", err.currentVersion);
    }
    throw err;
  }
}

// Waiting for an answer? Say so, and list what needs a person ("problem" is for blocked work)
await pm.createItem({ project_id: "APP", title: "Pick the launch date", status: "waiting", waiting_on: "person" });
const needsMe = await pm.listItems({ project_id: "APP", waiting_on: "person" });

// Conditional polling: free 304 when nothing changed
const poll1 = await pm.listItems({ project_id: "APP" });
if (poll1.modified && poll1.etag) {
  const poll2 = await pm.listItems({ project_id: "APP", ifNoneMatch: poll1.etag });
  console.log("Changed?", poll2.modified);
}
```

It needs a key: create a free test key at <https://dev-projectmate.ai-no-te.io>.

## Scoped clients, review gates, webhooks, and scoped embeds

Reuse one API key across multiple workspaces or actors with `withContext`, configure human review gates (`require_review`), manage signed outbound HTTPS webhooks (`X-ProjectMate-Signature: t=<unix>,v1=<hex>`), and mint project/scope-restricted embed tokens:

```ts
const teamBoard = pm.withContext({ workspace: "acme", actor: "alice@acme.example", actorKind: "person" });

// Require a person to approve items in `in_review` before moving them to `done`
await teamBoard.setSettings({ require_review: true });

// Register an outbound HTTPS webhook (up to 5 per workspace; `secret` is returned once)
const { webhook } = await teamBoard.createWebhook({
  url: "https://hooks.acme.example/project-mate",
  events: ["item.status_changed", "item.stale", "comment.created"],
});

// Mint a project- and capability-scoped embed token (valid scopes omit reads, which are always allowed). First add the origin
// to this key's allowed origins in the console: any other is refused with `origin_not_allowed`
const { token, embed_url } = await teamBoard.mintEmbedToken({
  origin: "https://app.acme.example",
  actor: "alice@acme.example",
  actor_kind: "person",
  project_ids: ["APP"],
  scopes: ["items:create", "items:status", "comments:create"],
});
```

## Check a webhook delivery

Pass the body exactly as received, before any JSON parsing. `verifyWebhook` checks the signature and that the delivery is at most 5 minutes old, then returns the event:

```ts
import { verifyWebhook, WebhookSignatureError } from "ains-project-mate";

export async function POST(request: Request): Promise<Response> {
  try {
    const event = await verifyWebhook({
      payload: await request.text(),
      signature: request.headers.get("x-projectmate-signature"),
      secret: process.env.PROJECT_MATE_WEBHOOK_SECRET!,
    });
    console.log(event.type, event.item?.key);
    return new Response("ok");
  } catch (err) {
    if (err instanceof WebhookSignatureError) return new Response("bad signature", { status: 400 });
    throw err;
  }
}
```

A delivery can arrive twice: keep the `event.id` values you handled.

## Links

- Docs: <https://dev-projectmate.ai-no-te.io/docs/tracker/quickstart>
- OpenAPI: <https://dev-projectmate.ai-no-te.io/docs/tracker/openapi.json>
- API base URL: `https://projects.ai-no-te.io`
