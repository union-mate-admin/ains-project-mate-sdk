import { test } from "node:test";
import assert from "node:assert/strict";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import type { AddressInfo } from "node:net";
import {
  AssignedConflictError,
  AuthenticationError,
  BalanceEmptyError,
  ConflictError,
  DEFAULT_BASE_URL,
  ForbiddenError,
  IdempotencyConflictError,
  NotFoundError,
  PreconditionFailedError,
  ProjectMate,
  RateLimitError,
  VersionConflictError,
} from "../src/index.ts";

interface RecordedRequest {
  method: string;
  path: string;
  query: Record<string, string>;
  headers: Record<string, string | string[] | undefined>;
  body: any;
}

async function withMockServer(
  handler: (req: RecordedRequest, res: ServerResponse) => void,
  fn: (baseUrl: string, requests: RecordedRequest[]) => Promise<void>,
) {
  const requests: RecordedRequest[] = [];
  const server = createServer((req: IncomingMessage, res: ServerResponse) => {
    const chunks: Buffer[] = [];
    req.on("data", (c) => chunks.push(c));
    req.on("end", () => {
      const raw = Buffer.concat(chunks).toString("utf8");
      const u = new URL(req.url ?? "/", "http://127.0.0.1");
      const rec: RecordedRequest = {
        method: req.method ?? "GET",
        path: u.pathname,
        query: Object.fromEntries(u.searchParams.entries()),
        headers: req.headers,
        body: raw ? JSON.parse(raw) : undefined,
      };
      requests.push(rec);
      handler(rec, res);
    });
  });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", ok));
  const { port } = server.address() as AddressInfo;
  try {
    await fn(`http://127.0.0.1:${port}`, requests);
  } finally {
    await new Promise<void>((ok) => server.close(() => ok()));
  }
}

function sendJson(res: ServerResponse, status: number, body: unknown, headers: Record<string, string> = {}) {
  res.writeHead(status, { "content-type": "application/json", ...headers });
  res.end(JSON.stringify(body));
}

test("defaults, secret non-exposure, constructor validation, and path segment safety", () => {
  assert.equal(DEFAULT_BASE_URL, "https://projects.ai-no-te.io");
  assert.throws(() => new ProjectMate({ apiKey: "" }), /apiKey is required/);
  assert.throws(() => new ProjectMate({ apiKey: "k", maxRetries: -1 }), RangeError);
  assert.throws(() => new ProjectMate({ apiKey: "k", timeoutMs: 0 }), RangeError);
  assert.throws(() => new ProjectMate({ apiKey: "k", maxRetryDelayMs: -1 }), RangeError);

  const pm = new ProjectMate({ apiKey: "ainsb_test_secret_123", baseUrl: "https://projects.example", fetch: async () => new Response("{}") });
  assert.ok(!JSON.stringify(pm).includes("ainsb_test_secret_123"), "apiKey must not be enumerable");
  for (const bad of ["", ".", "..", "APP/1", "APP%2F1", "APP 1", "APP-1\n"]) {
    assert.throws(() => pm.getItem(bad), RangeError, `rejects ${JSON.stringify(bad)}`);
  }
});

test("an id that cannot be sent as a header is refused at once, by name, and nothing is sent", async () => {
  let sent = 0;
  const pm = new ProjectMate({ apiKey: "k", fetch: async () => { sent++; return new Response("{}"); }, sleep: async () => { throw new Error("retried"); } });
  for (const [name, ctx] of [["actor", { actor: "山田" }], ["workspace", { workspace: "é" }], ["session", { session: "a b" }]] as const) {
    await assert.rejects(pm.listProjects(undefined, ctx), (e: Error) => e instanceof RangeError && e.message.startsWith(`${name} can only have`));
  }
  assert.equal(sent, 0);
});

test("full v1+v2 lifecycle over HTTP: items, ETag 304, assign-next, review, webhooks, embed tokens", async () => {
  let etag = '"v1"';
  await withMockServer(
    (req, res) => {
      if (req.method === "GET" && req.path === "/tracker/v1/projects") {
        return sendJson(res, 200, { projects: [{ id: "APP", key: "APP", name: "App Launch" }] });
      }
      if (req.method === "POST" && req.path === "/tracker/v1/projects") {
        return sendJson(res, 201, { project: { id: req.body.key, key: req.body.key, name: req.body.name } });
      }
      if (req.method === "POST" && req.path === "/tracker/v1/items") {
        return sendJson(res, 201, {
          item: {
            id: "APP-1",
            key: "APP-1",
            project_id: req.body.project_id,
            title: req.body.title,
            status: req.body.status ?? "backlog",
            priority: req.body.priority ?? "medium",
            links: req.body.links ?? [],
            version: 1,
            updated_by: req.headers["ains-actor"],
            updated_by_kind: req.headers["ains-actor-kind"],
          },
        });
      }
      if (req.method === "GET" && req.path === "/tracker/v1/items") {
        if (req.headers["if-none-match"] === etag) {
          res.writeHead(304, { etag });
          return res.end();
        }
        if (req.query.cursor === "p2") {
          return sendJson(res, 200, { items: [{ id: "APP-2", key: "APP-2", project_id: "APP", title: "Second", status: "backlog", priority: "low", version: 1 }] }, { etag });
        }
        return sendJson(
          res,
          200,
          {
            items: [{ id: "APP-1", key: "APP-1", project_id: "APP", title: "First", status: "backlog", priority: "high", version: 1 }],
            ...(req.query.limit === "1" ? { next_cursor: "p2" } : {}),
          },
          { etag },
        );
      }
      if (req.method === "GET" && req.path === "/tracker/v1/items/APP-1") {
        return sendJson(res, 200, { item: { id: "APP-1", key: "APP-1", project_id: "APP", title: "First", status: "in_review", priority: "high", version: 2 } });
      }
      if (req.method === "PATCH" && req.path === "/tracker/v1/items/APP-1") {
        etag = '"v2"';
        return sendJson(res, 200, { item: { id: "APP-1", key: "APP-1", project_id: "APP", title: "First", status: req.body.status ?? "in_review", priority: "high", version: 2 } });
      }
      if (req.method === "DELETE" && req.path === "/tracker/v1/items/APP-1") {
        res.writeHead(204);
        return res.end();
      }
      if (req.method === "POST" && req.path === "/tracker/v1/items/assign-next") {
        if (req.body?.filter?.tag === "empty") {
          res.writeHead(204);
          return res.end();
        }
        return sendJson(res, 200, {
          item: { id: "APP-1", key: "APP-1", project_id: "APP", title: "First", status: "in_progress", priority: "high", version: 2 },
          assignment: { assignee: "worker-1", session: "sess-1", lease_until: "2026-12-21T10:00:00Z", state: "active" },
        });
      }
      if (req.method === "POST" && req.path === "/tracker/v1/items/APP-1/assign") {
        return sendJson(res, 200, {
          item: { id: "APP-1", key: "APP-1", project_id: "APP", title: "First", status: "in_progress", priority: "high", version: 2 },
          assignment: { assignee: "worker-1", lease_until: "2026-12-21T10:00:00Z", state: "active" },
        });
      }
      if (req.method === "POST" && req.path === "/tracker/v1/items/APP-1/assign/renew") {
        return sendJson(res, 200, { assignment: { assignee: "worker-1", lease_until: "2026-12-21T10:30:00Z", state: "active" } });
      }
      if (req.method === "PATCH" && req.path === "/tracker/v1/items/APP-1/assign") {
        return sendJson(res, 200, { assignment: { assignee: "worker-1", lease_until: "2026-12-21T10:30:00Z", state: "active" } });
      }
      if (req.method === "DELETE" && req.path === "/tracker/v1/items/APP-1/assign") {
        res.writeHead(204);
        return res.end();
      }
      if (req.method === "POST" && req.path === "/tracker/v1/items/APP-1/comments") {
        return sendJson(res, 201, { comment: { id: "c1", text: req.body.text, author: req.headers["ains-actor"] } });
      }
      if (req.method === "GET" && req.path === "/tracker/v1/items/APP-1/comments") {
        return sendJson(res, 200, { comments: [{ id: "c1", text: "Ready", author: "worker-1" }] });
      }
      if (req.method === "GET" && req.path === "/tracker/v1/items/APP-1/history") {
        return sendJson(res, 200, { history: [{ id: "h1", action: "created", actor: "planner" }] });
      }
      if (req.method === "GET" && req.path === "/tracker/v1/sessions") {
        return sendJson(res, 200, { sessions: [{ id: "sess-1", actor: "worker-1", state: "active", items: ["APP-1"] }] });
      }
      if (req.method === "PATCH" && req.path === "/tracker/v1/sessions/sess-1") {
        return sendJson(res, 200, { session: { id: "sess-1", actor: "worker-1", label: req.body.label, state: "active", items: [] } });
      }
      if (req.method === "POST" && req.path === "/tracker/v1/sessions/sess-1/end") {
        return sendJson(res, 200, { session: { id: "sess-1", state: "ended" }, released: ["APP-1"] });
      }
      if (req.method === "DELETE" && req.path === "/tracker/v1/actors/worker-1/assignments") {
        return sendJson(res, 200, { actor: "worker-1", released: ["APP-1"] });
      }
      if (req.method === "GET" && req.path === "/tracker/v1/workspace/settings") {
        return sendJson(res, 200, { settings: { require_assignment: false, require_review: true, takeover: "stale_only" } });
      }
      if (req.method === "PATCH" && req.path === "/tracker/v1/workspace/settings") {
        return sendJson(res, 200, { settings: { require_assignment: false, require_review: req.body.require_review, takeover: "stale_only" } });
      }
      if (req.method === "GET" && req.path === "/tracker/v1/workspace/webhooks") {
        return sendJson(res, 200, { webhooks: [{ id: "wh_1", url: "https://hooks.example/pm", events: ["item.status_changed"], enabled: true }] });
      }
      if (req.method === "POST" && req.path === "/tracker/v1/workspace/webhooks") {
        return sendJson(res, 201, { webhook: { id: "wh_1", url: req.body.url, events: req.body.events, enabled: true, secret: "whsec_demo" } });
      }
      if (req.method === "PATCH" && req.path === "/tracker/v1/workspace/webhooks/wh_1") {
        return sendJson(res, 200, { webhook: { id: "wh_1", url: "https://hooks.example/pm", events: ["item.status_changed"], enabled: req.body.enabled } });
      }
      if (req.method === "DELETE" && req.path === "/tracker/v1/workspace/webhooks/wh_1") {
        res.writeHead(204);
        return res.end();
      }
      if (req.method === "GET" && req.path === "/tracker/v1/workspace/export") {
        return sendJson(res, 200, { workspace: "team-1", projects: [], items: [] });
      }
      if (req.method === "DELETE" && req.path === "/tracker/v1/workspace") {
        return sendJson(res, 200, { deleted: true, workspace: "team-1" });
      }
      if (req.method === "POST" && req.path === "/tracker/v1/embed/tokens") {
        return sendJson(res, 201, {
          token: "trk_em_abc",
          expires_at: "2026-12-21T10:02:00Z",
          embed_id: "e0123456789abcdef",
          embed_url: "https://projects.example/tracker/embed/e/e0123456789abcdef/",
        });
      }
      if (req.method === "GET" && req.path === "/tracker/v1/openapi.json") {
        return sendJson(res, 200, { openapi: "3.1.0", info: { title: "Project Mate" } });
      }
      return sendJson(res, 404, { error: { code: "not_found", message: "Unknown route" } });
    },
    async (baseUrl, reqs) => {
      const pm = new ProjectMate({ apiKey: "ainsb_test_key", baseUrl, workspace: "team-1", actor: "planner", actorKind: "person" });

      assert.equal((await pm.listProjects()).projects?.length, 1);
      assert.equal((await pm.createProject({ key: "APP", name: "App Launch" })).project?.key, "APP");

      const created = await pm.createItem({
        project_id: "APP",
        title: "Ship v2",
        priority: "high",
        links: [{ label: "PR #42", url: "https://github.com/union-mate/ains-project-mate-sdk/pull/42" }],
      });
      assert.equal(created.item?.updated_by, "planner");
      assert.equal(created.item?.links?.length, 1);

      // ETag 200 -> free 304
      const p1 = await pm.listItems({ project_id: "APP" });
      assert.equal(p1.modified, true);
      assert.equal(p1.etag, '"v1"');
      const p2 = await pm.listItems({ project_id: "APP", ifNoneMatch: p1.etag });
      assert.equal(p2.modified, false);

      // Pagination helper
      const ids: string[] = [];
      for await (const it of pm.iterItems({ project_id: "APP", limit: 1 })) ids.push(it.id);
      assert.deepEqual(ids, ["APP-1", "APP-2"]);

      // Agent scoped context + v2 assign-next filters + 204
      const agent = pm.withContext({ actor: "worker-1", actorKind: "agent", session: "sess-1" });
      const taken = await agent.assignNext({ filter: { project_id: "APP", unblocked_only: true, exclude_tags: ["human-only"] } });
      assert.equal(taken?.item?.id, "APP-1");
      assert.equal(await agent.assignNext({ filter: { tag: "empty" } }), null);

      await agent.renewAssignment("APP-1", { lease_seconds: 600 });
      await agent.setHandoffNote("APP-1", { note: "Ready for review" });
      const updated = await agent.updateItem("APP-1", { expected_version: 1, status: "in_review" });
      assert.equal(updated.item?.status, "in_review");
      await agent.releaseItem("APP-1");
      await agent.assignItem("APP-1");

      assert.equal((await agent.addComment("APP-1", { text: "Pushed preview" })).comment?.author, "worker-1");
      assert.equal((await pm.listComments("APP-1")).comments?.length, 1);
      assert.equal((await pm.listHistory("APP-1", { order: "asc" })).history?.length, 1);

      assert.equal((await pm.listSessions()).sessions?.length, 1);
      await pm.labelSession("sess-1", { label: "Nightly" });
      assert.deepEqual((await pm.endSession("sess-1", { mode: "release" })).released, ["APP-1"]);
      assert.deepEqual((await pm.releaseActorAssignments("worker-1")).released, ["APP-1"]);

      // v2 settings + webhooks CRUD
      assert.equal((await pm.setSettings({ require_review: true })).settings?.require_review, true);
      assert.equal((await pm.getSettings()).settings?.require_review, true);
      const wh = await pm.createWebhook({ url: "https://hooks.example/pm", events: ["item.status_changed"] });
      assert.equal(wh.webhook?.id, "wh_1");
      assert.equal((await pm.listWebhooks()).webhooks?.length, 1);
      assert.equal((await pm.updateWebhook("wh_1", { enabled: false })).webhook?.enabled, false);
      await pm.deleteWebhook("wh_1");

      // v2 embed tokens with scopes & project_ids
      const tok = await pm.mintEmbedToken({
        origin: "https://dev-brain.ai-no-te.io",
        actor: "alice@example.com",
        actor_kind: "person",
        scopes: ["items:read", "comments:create"],
        project_ids: ["APP"],
      });
      assert.equal(tok.token, "trk_em_abc");
      const embedReq = reqs.find((r) => r.path === "/tracker/v1/embed/tokens")!;
      assert.deepEqual(embedReq.body.scopes, ["items:read", "comments:create"]);
      assert.deepEqual(embedReq.body.project_ids, ["APP"]);

      assert.equal((await pm.exportWorkspace()).workspace, "team-1");
      assert.equal((await pm.getItem("APP-1")).item?.id, "APP-1");
      await pm.removeItem("APP-1", { expected_version: 2 });
      assert.equal((await pm.openapi()).info && (await pm.openapi() as any).info.title, "Project Mate");
      assert.equal((await pm.deleteWorkspace()).deleted, true);
    },
  );
});

test("a 429 that outlasts the retries is thrown at once; one they can wait out is retried", async () => {
  const run = async (after: string) => {
    let calls = 0;
    const waits: number[] = [];
    const pm = new ProjectMate({
      apiKey: "ainsb_test_mock", baseUrl: "https://projects.example", maxRetries: 2, sleep: async (ms: number) => { waits.push(ms); },
      fetch: async () => { calls++; return new Response(JSON.stringify({ error: { code: "rate_limited", message: "Used up." } }), { status: 429, headers: { "content-type": "application/json", "retry-after": after } }); },
    });
    await assert.rejects(() => pm.listProjects(), (e: unknown) => e instanceof RateLimitError && e.retryAfterMs === Number(after) * 1000);
    return { calls, waits };
  };
  assert.deepEqual(await run("36000"), { calls: 1, waits: [] });
  assert.deepEqual(await run("61"), { calls: 3, waits: [60_000, 60_000] }); // the end of a minute's limit, rounded up
});

test("typed error classification and retries reusing identical Idempotency-Key", async () => {
  const seenKeys: string[] = [];
  let calls = 0;
  const mockFetch: typeof fetch = async (input) => {
    const req = input as Request;
    calls++;
    const ik = req.headers.get("idempotency-key");
    if (ik) seenKeys.push(ik);
    if (calls === 1) return new Response(JSON.stringify({ error: { code: "rate_limited", message: "Slow down." } }), { status: 429, headers: { "content-type": "application/json", "retry-after": "0" } });
    if (calls === 2) return new Response(JSON.stringify({ error: { code: "conflict", detail: "in_progress", message: "Still running." } }), { status: 409, headers: { "content-type": "application/json" } });
    return new Response(JSON.stringify({ project: { id: "RET", key: "RET", name: "Retried" } }), { status: 201, headers: { "content-type": "application/json" } });
  };

  const client = new ProjectMate({ apiKey: "ainsb_test_mock", baseUrl: "https://projects.example", fetch: mockFetch, sleep: async () => {}, maxRetries: 2 });
  const res = await client.createProject({ key: "RET", name: "Retried" });
  assert.equal(res.project?.key, "RET");
  assert.equal(calls, 3);
  assert.equal(seenKeys.length, 3);
  assert.equal(new Set(seenKeys).size, 1, "Idempotency-Key must stay identical across retries");

  const errClient = (status: number, error: Record<string, unknown>, headers: Record<string, string> = {}) =>
    new ProjectMate({
      apiKey: "ainsb_test_mock",
      baseUrl: "https://projects.example",
      maxRetries: 0,
      sleep: async () => {},
      fetch: async () => new Response(JSON.stringify({ error }), { status, headers: { "content-type": "application/json", ...headers } }),
    });

  await assert.rejects(() => errClient(401, { code: "invalid_key", message: "Bad key." }).listProjects(), AuthenticationError);
  await assert.rejects(() => errClient(402, { code: "balance_empty", message: "No funds." }).listProjects(), BalanceEmptyError);
  await assert.rejects(() => errClient(403, { code: "forbidden", detail: "review_required", message: "Submit to in_review." }).listProjects(), ForbiddenError);
  await assert.rejects(() => errClient(404, { code: "not_found", message: "Missing." }).getItem("APP-99"), NotFoundError);
  await assert.rejects(() => errClient(412, { code: "precondition_failed", detail: "assignment_required", message: "Hold first." }).listProjects(), PreconditionFailedError);
  await assert.rejects(
    () => errClient(429, { code: "rate_limited", message: "Busy." }, { "retry-after": "2" }).listProjects(),
    (e: unknown) => e instanceof RateLimitError && e.retryAfterMs === 2000,
  );
  await assert.rejects(
    () => errClient(409, { code: "version_conflict", detail: "stale", data: { current_version: 42 }, message: "Stale." }).updateItem("APP-1", { expected_version: 1 }),
    (e: unknown) => e instanceof VersionConflictError && e.currentVersion === 42,
  );
  await assert.rejects(
    () => errClient(409, { code: "conflict", detail: "assigned", data: { holder: "worker-1", session: "sess-1" }, message: "Held." }).updateItem("APP-1", { expected_version: 1 }),
    (e: unknown) => e instanceof AssignedConflictError && e.holder === "worker-1" && e.session === "sess-1",
  );
  await assert.rejects(
    () => errClient(409, { code: "conflict", detail: "key_taken", message: "Project key already exists." }).createProject({ key: "DUP", name: "Dup" }),
    (e: unknown) => e instanceof ConflictError && !(e instanceof IdempotencyConflictError),
  );
  await assert.rejects(
    () => errClient(409, { code: "conflict", detail: "key_taken", message: "Idempotency-Key reused with different body." }).createProject({ key: "DUP", name: "Dup" }),
    IdempotencyConflictError,
  );
});

test("a waiting item says what it waits for: sent on create and update, cleared with null, and a list narrows to it", async () => {
  await withMockServer(
    (req, res) => (req.method === "GET" ? sendJson(res, 200, { items: [] }) : sendJson(res, 200, { item: { id: "APP-1", ...req.body } })),
    async (baseUrl, reqs) => {
      const pm = new ProjectMate({ apiKey: "ainsb_test_key", baseUrl });
      const made = await pm.createItem({ title: "Pick a name", status: "waiting", waiting_on: "person" });
      assert.equal(made.item?.waiting_on, "person");
      await pm.updateItem("APP-1", { expected_version: 1, waiting_on: "problem" });
      await pm.updateItem("APP-1", { expected_version: 2, waiting_on: null });
      await pm.listItems({ waiting_on: "person" });
      for await (const _ of pm.iterItems({ waiting_on: "problem" })) assert.fail("no items");
      assert.deepEqual(reqs.slice(0, 3).map((r) => r.body.waiting_on), ["person", "problem", null]);
      assert.deepEqual(reqs.slice(3).map((r) => r.query.waiting_on), ["person", "problem"]);
    },
  );
});
