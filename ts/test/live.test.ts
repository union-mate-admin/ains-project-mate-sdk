// Against the real API, with agents competing for the same items. It needs a test key (free, a sandbox cleared after 24 h):
//   AINS_API_KEY=ainsb_test_... node --experimental-strip-types --test test/live.test.ts
// Without a key it is skipped. It refuses a live key: it must never write to a customer's boards or cost anything.
import { test } from "node:test";
import assert from "node:assert/strict";
import { ProjectMate, VersionConflictError } from "../src/index.ts";

const KEY = process.env.AINS_API_KEY ?? "";
// A test key may make 20 calls a minute, so the run is sized to end within about two of those minutes: the calls that wait are
// the limit at work, not a fault.
const AGENTS = 6, FIRST = 6;

test("real API: competing agents never hold the same item, and no item starts before what it waits for", { skip: !KEY && "no AINS_API_KEY", timeout: 240_000 }, async () => {
  assert.ok(KEY.startsWith("ainsb_test_"), "this test only runs with a test key (ainsb_test_...)");
  const run = `live-ts-${Date.now().toString(36)}`;
  const as = (actor: string) => new ProjectMate({ apiKey: KEY, baseUrl: process.env.AINS_BASE_URL, workspace: run, actor, actorKind: "agent", session: `${run}-${actor}`, maxRetries: 5 });
  const setup = as("setup");
  try {
    await setup.createProject({ key: "LIVE", name: "Live test" });
    const first: string[] = [];
    for (let i = 0; i < FIRST; i++) first.push((await setup.createItem({ project_id: "LIVE", title: `Step ${i}` })).item!.id);
    // one more that waits for all of them, with the highest priority: only the order rule can hold it back
    const last = (await setup.createItem({ project_id: "LIVE", title: "Finish", priority: "urgent", linked_ids: first })).item!.id;

    const taken: { id: string; by: string }[] = [], done = new Set<string>();
    const deadline = Date.now() + 170_000;
    await Promise.all(Array.from({ length: AGENTS }, async (_, n) => {
      const me = as(`worker-${n}`);
      while (done.size <= FIRST && Date.now() < deadline) {
        const got = await me.assignNext({ filter: { project_id: "LIVE", unblocked_only: true } });
        if (!got?.item) { await new Promise((ok) => setTimeout(ok, 5_000)); continue; }
        const { id, version } = got.item;
        taken.push({ id, by: `worker-${n}` });
        if (id === last) assert.deepEqual(first.filter((f) => !done.has(f)), [], "the last item was given out before what it waits for");
        await me.updateItem(id, { expected_version: version, status: "done" });
        done.add(id);
      }
    }));
    assert.deepEqual(taken.map((t) => t.id).sort(), [...first, last].sort(), "each item given out exactly once");
    assert.ok(new Set(taken.map((t) => t.by)).size > 1, "more than one agent got work");
    assert.equal(taken.at(-1)!.id, last);

    // two writers with the same version: one wins, the other is refused
    const it = (await setup.createItem({ project_id: "LIVE", title: "Contested" })).item!;
    const both = await Promise.allSettled(["a", "b"].map((w) => as(w).updateItem(it.id, { expected_version: it.version, title: `by ${w}` })));
    assert.equal(both.filter((r) => r.status === "fulfilled").length, 1);
    assert.ok((both.find((r) => r.status === "rejected") as PromiseRejectedResult).reason instanceof VersionConflictError);

    // asking again when nothing changed
    const one = await setup.listItems({ project_id: "LIVE" });
    assert.ok(one.modified && one.etag);
    assert.equal((await setup.listItems({ project_id: "LIVE", ifNoneMatch: one.etag! })).modified, false);
  } finally {
    await setup.deleteWorkspace();
  }
});
