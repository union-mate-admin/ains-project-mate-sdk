// Run: AINS_API_KEY=ainsb_test_... node --experimental-strip-types examples/quickstart.ts
import { ProjectMate, VersionConflictError } from "../src/index.ts";

const pm = new ProjectMate({
  apiKey: process.env.AINS_API_KEY!,
  baseUrl: process.env.AINS_BASE_URL,
  workspace: "quickstart",
  actor: "agent-1",
  actorKind: "agent",
  session: "run-1",
});

const { project } = await pm.createProject({ key: "APP", name: "Launch" });
const { item } = await pm.createItem({ project_id: project!.key, title: "Write onboarding guide", priority: "high" });
console.log("Created:", item!.id, "v" + item!.version);

const taken = await pm.assignNext({ filter: { project_id: "APP" } });
if (taken?.item) {
  await pm.addComment(taken.item.id, { text: "Draft complete." });
  try {
    const { item: done } = await pm.updateItem(taken.item.id, { expected_version: taken.item.version, status: "done" });
    console.log("Done:", done!.id, "updated_by:", done!.updated_by);
  } catch (err) {
    if (err instanceof VersionConflictError) console.log("Conflict; current version:", err.currentVersion);
    throw err;
  }
}

const poll1 = await pm.listItems({ project_id: "APP" });
if (poll1.modified && poll1.etag) {
  const poll2 = await pm.listItems({ project_id: "APP", ifNoneMatch: poll1.etag });
  console.log("Unchanged poll modified?", poll2.modified);
}

await pm.deleteWorkspace();
