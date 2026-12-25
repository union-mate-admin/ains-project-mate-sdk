// Walks the path a new customer walks, as it is written today: the live docs' commands, the published packages' own README
// samples, the MCP server, and the mistakes people make first. It needs a test key (AINS_API_KEY=ainsb_test_...) and refuses any
// other: nothing here is charged. Each part works in a workspace of its own and deletes it at the end.
//   node scripts/new-customer.mjs [docs|ts|python|mcp|errors ...]        (all parts when none is named)
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const KEY = process.env.AINS_API_KEY ?? "";
if (!KEY.startsWith("ainsb_test_")) { console.error("Set AINS_API_KEY to a test key (ainsb_test_...)."); process.exit(2); }
const API = "https://projects.ai-no-te.io/tracker/v1", DOCS = "https://dev-projectmate.ai-no-te.io/docs/tracker";
const dir = mkdtempSync(join(tmpdir(), "new-customer-")), run = `walk-${Date.now().toString(36)}`;
const problems = [];
const check = (ok, what, detail = "") => { console.log(`${ok ? "ok  " : "FAIL"} ${what}${detail ? `  ${detail}` : ""}`); if (!ok) problems.push(what); };
const hide = (s) => s.replaceAll(KEY, "<key>").replace(/"(secret|token|embed_url)"\s*:\s*"[^"]*"/g, '"$1":"<hidden>"');
const sleep = (s) => new Promise((ok) => setTimeout(ok, s * 1000));

/** One call; a test key makes 20 a minute, so a 429 that ends within two minutes is waited out. */
async function call(method, path, { body, raw, headers = {}, key = KEY, workspace = run } = {}) {
  let waits = 15;
  for (;;) {
    const res = await fetch(path.startsWith("http") ? path : API + path, { method, body: raw ?? (body && JSON.stringify(body)),
      headers: { ...(key && { authorization: `Bearer ${key}` }), "ains-workspace": workspace, ...((body || raw) && { "content-type": "application/json" }), "idempotency-key": crypto.randomUUID(), ...headers } });
    const text = await res.text(), after = Number(res.headers.get("retry-after") ?? 0);
    if (res.status === 429 && after <= 120) { await sleep(after || 5); continue; }
    if (res.status === 429) { console.error(`The test key's calls for the day are used up (${after} s left).`); process.exit(3); }
    let json; try { json = JSON.parse(text); } catch { /* not JSON */ }
    if (json?.error?.detail === "sandbox_limit" && waits-- > 0) { await sleep(20); continue; } // the SDKs' live test may hold the key's other workspaces
    return { status: res.status, text, json, headers: res.headers };
  }
}
const clear = async (workspace) => { const r = await call("DELETE", "/workspace", { workspace }); check(r.status < 300, `${workspace}: deleted`, `${r.status} ${hide(r.text).slice(0, 200)}`); };

/** The shell blocks of a docs page, run in order in one shell. curl is wrapped: it adds the workspace, waits out the test key's
 *  rate and notes each answer; the command itself runs as the page has it. */
async function docs(page) {
  const md = await (await fetch(`${DOCS}/${page}.md`)).text(), ws = `${run}-${page}`, log = join(dir, `${page}.log`);
  const blocks = [...md.matchAll(/^([ \t]*)```(?:bash|sh)\n([\s\S]*?)^\1```/gm)].map((m) => m[2].replace(new RegExp(`^${m[1]}`, "gm"), "")).filter((b) => /\bcurl\b/.test(b));
  check(blocks.length > 0, `${page}: has commands to run`);
  const file = join(dir, `${page}.sh`);
  writeFileSync(file, `curl() {
  local ws=(-H "AINS-Workspace: ${ws}") a; for a in "$@"; do [[ "$a" == AINS-Workspace:* ]] && ws=(); done
  while :; do
    local code; code=$(command curl -sS -o "${dir}/body" -D "${dir}/head" -w '%{http_code}' "$@" "\${ws[@]}")
    [ "$code" = 429 ] || break; local s; s=$(grep -i '^retry-after:' "${dir}/head" | tr -dc 0-9); [ "\${s:-5}" -gt 120 ] && exit 3; sleep "\${s:-5}"
  done
  printf '%s\\t%s\\n' "$code" "$(tr '\\n\\t' '  ' < "${dir}/body")" >> "${log}"; cat "${dir}/body"
}
${blocks.join("\n").replaceAll("AINS-Workspace: team-a", `AINS-Workspace: ${ws}`)}
`);
  const r = spawnSync("bash", [file], { encoding: "utf8", env: { ...process.env, AINS_API_KEY: KEY }, timeout: 400_000 });
  let answers = []; try { answers = readFileSync(log, "utf8").trim().split("\n").map((l) => l.split("\t")); } catch { /* no call was made */ }
  const wanted = blocks.join("\n").match(/\bcurl\b/g).length;
  check(answers.length === wanted, `${page}: every command ran`, `${answers.length} of ${wanted}${r.stderr ? ` ${hide(r.stderr).slice(0, 300)}` : ""}`);
  answers.forEach(([code, body], i) => check(/^2/.test(code), `${page}: command ${i + 1} answers ${code}`, hide(body).slice(0, 260)));
  await clear(ws);
  return answers;
}

/** The first sample of a published package's README, as it is, except for a workspace of its own. */
const sample = (readme, lang, ws) => readme.match(new RegExp("```" + lang + "\\n([\\s\\S]*?)```"))[1].replaceAll("team-alpha", ws);
async function pkg(lang) {
  const ws = `${run}-${lang}`, env = { ...process.env, AINS_API_KEY: KEY };
  const sh = (cmd, args) => spawnSync(cmd, args, { cwd: dir, encoding: "utf8", env, timeout: 300_000 });
  const mine = process.env.README_FROM === "repo" && ((d) => readFileSync(new URL(`../${d}/README.md`, import.meta.url), "utf8")); // before a release: the samples and the packages about to be published
  const from = (d) => fileURLToPath(new URL(`../${d}`, import.meta.url));
  let r, readme, version;
  if (lang === "ts") {
    writeFileSync(join(dir, "package.json"), '{"type":"module"}');
    let what = "ains-project-mate";
    if (mine) { r = sh("npm", ["ci", "--prefix", from("ts"), "--no-audit", "--no-fund"]); r = sh("npm", ["pack", from("ts"), "--silent"]); what = `./${r.stdout.trim().split("\n").pop()}`; }
    r = sh("npm", ["install", what, "--no-audit", "--no-fund"]); check(r.status === 0, "npm install ains-project-mate", r.stderr.slice(-300));
    readme = readFileSync(join(dir, "node_modules/ains-project-mate/README.md"), "utf8"); version = JSON.parse(readFileSync(join(dir, "node_modules/ains-project-mate/package.json"), "utf8")).version;
    if (mine) readme = mine("ts");
    writeFileSync(join(dir, "sample.ts"), sample(readme, "ts", ws)); r = sh("node", ["--experimental-strip-types", "--no-warnings", "sample.ts"]);
  } else {
    r = sh("python3", ["-m", "venv", "venv"]); r = sh("venv/bin/pip", ["install", "-q", mine ? from("python") : "ains-project-mate"]); check(r.status === 0, "pip install ains-project-mate", r.stderr.slice(-300));
    const m = JSON.parse(sh("venv/bin/python", ["-c", "import importlib.metadata as m, json; d = m.metadata('ains-project-mate'); print(json.dumps([d['Version'], d.get_payload()]))"]).stdout); [version, readme] = m;
    if (mine) readme = mine("python");
    writeFileSync(join(dir, "sample.py"), sample(readme, "python", ws)); r = sh("venv/bin/python", ["sample.py"]);
  }
  check(r.status === 0, `${lang}: the README's first sample runs (${version})`, hide(`${r.stdout} ${r.stderr.slice(-900)}`).trim());
  await clear(ws);
}

async function mcp() {
  const ws = `${run}-mcp`;
  let id = 0; const rpc = async (method, params) => (await call("POST", "/mcp", { body: { jsonrpc: "2.0", id: ++id, method, params }, workspace: ws, headers: { "ains-actor": "coding-agent", "ains-session": "run-1", accept: "application/json, text/event-stream" } })).json;
  const init = await rpc("initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "new-customer", version: "1" } });
  check(init?.result?.serverInfo, "mcp: initialize", JSON.stringify(init?.result ?? init).slice(0, 700));
  const tools = (await rpc("tools/list"))?.result?.tools ?? []; check(tools.length > 0, "mcp: tools", tools.map((t) => t.name).join(" "));
  const tool = async (name, args, fine = true) => { const r = (await rpc("tools/call", { name, arguments: args })); check(fine ? r?.result && !r.result.isError : r?.result?.isError || r?.error, `mcp: ${name}${fine ? "" : " is refused"}`, hide(JSON.stringify(r?.result?.content ?? r?.error ?? r)).slice(0, 420)); return r?.result; };
  const plans = JSON.stringify(await tool("plans_and_prices", {})); check(plans.includes("$99 a month"), "mcp: plans_and_prices names the App price");
  await tool("project_list", {}); await tool("assign_next", { project_id: "APP" }, false);
  await tool("project_create", { key: "APP", name: "Launch" }); await tool("item_create", { project_id: "APP", title: "Write onboarding guide" });
  await tool("assign_next", { project_id: "APP", unblocked_only: true }); await tool("item_update", { id: "APP-1", status: "in_progress" }, false);
  // a second chat under the same name: it is told apart, and what the first one holds is not its to take
  await tool("who_am_i", { session: "run-2" }); await tool("assign", { id: "APP-1", session: "run-2" }, false);
  await tool("my_items", {});
  // holder and status stay in step, and an item that waits for another is not handed out
  const has = (r, w) => (r?.content?.[0]?.text ?? "").includes(w);
  check(has(await tool("item_get", { id: "APP-1" }), '"status":"in_progress"'), "mcp: a taken item shows in progress");
  await tool("release", { id: "APP-1" }); check(has(await tool("item_get", { id: "APP-1" }), '"status":"backlog"'), "mcp: a released item is backlog again");
  await tool("item_create", { project_id: "APP", title: "Choose the wording", status: "waiting" });
  await tool("item_create", { project_id: "APP", title: "Publish the wording", priority: "urgent", linked_ids: ["APP-2"] });
  check(has(await tool("assign_next", { project_id: "APP" }), '"id":"APP-1"'), "mcp: assign_next passes over an urgent item that is blocked");
  // several items in one call, a repeat that makes nothing twice, who is here, and a project that says what it is for
  const several = { project_id: "APP", request_id: "plan-1", items: [{ title: "Draft", ref: "draft" }, { title: "Send", linked_refs: ["draft"] }] };
  check(has(await tool("items_create", several), '"linked_ids":["APP-4"]'), "mcp: items_create links an item to an earlier one");
  await tool("items_create", several); check(!has(await tool("item_list", { project_id: "APP" }), '"id":"APP-6"'), "mcp: the same items_create again makes nothing twice");
  check(has(await tool("people_list", {}), "coding-agent"), "mcp: people_list names who works here");
  await tool("project_update", { key: "APP", description: "The launch, start to end" }); check(has(await tool("project_list", {}), "The launch, start to end"), "mcp: a project keeps its description");
  await clear(ws);
}

/** What people get wrong first: each answer must be a clean refusal that says what to do. Read the messages, not only the codes. */
async function errors() {
  const ws = `${run}-errors`, o = { workspace: ws };
  const refused = async (what, status, p) => { const r = await p; check(r.status === status && r.json?.error?.message, `errors: ${what}`, `${r.status} ${hide(r.text).slice(0, 420)}`); };
  await refused("no key", 401, call("GET", "/projects", { ...o, key: "" }));
  await refused("the example key", 401, call("GET", "/projects", { ...o, key: "ainsb_test_..." }));
  await refused("an item before its project", 422, call("POST", "/items", { ...o, body: { project_id: "APP", title: "x" } }));
  await refused("a project with no key", 422, call("POST", "/projects", { ...o, body: { name: "Launch" } }));
  await refused("a project key in small letters", 422, call("POST", "/projects", { ...o, body: { key: "my app", name: "Launch" } }));
  await call("POST", "/projects", { ...o, body: { key: "APP", name: "Launch" } });
  await refused("the same project twice", 409, call("POST", "/projects", { ...o, body: { key: "APP", name: "Launch" } }));
  await refused("a made-up status", 422, call("POST", "/items", { ...o, body: { project_id: "APP", title: "x", status: "todo" } }));
  await refused("a made-up priority", 422, call("POST", "/items", { ...o, body: { project_id: "APP", title: "x", priority: "P1" } }));
  await refused("a field that does not exist", 422, call("POST", "/items", { ...o, body: { project: "APP", title: "x" } }));
  await refused("broken JSON", 400, call("POST", "/items", { ...o, raw: "{'project_id':" }));
  await refused("no Content-Type", 415, call("POST", "/items", { ...o, raw: '{"project_id":"APP","title":"x"}', headers: { "content-type": "text/plain" } }));
  const { json } = await call("POST", "/items", { ...o, body: { project_id: "APP", title: "x" } });
  await refused("a change with no version", 422, call("PATCH", `/items/${json.item.id}`, { ...o, body: { status: "done" } }));
  await refused("a stale version", 409, call("PATCH", `/items/${json.item.id}`, { ...o, body: { expected_version: 1, status: "done" } }));
  await refused("a wrong address", 404, call("GET", "/tasks", o));
  await clear(ws);
}

const parts = { docs: async () => { await docs("quickstart"); await docs("shared-boards"); }, ts: () => pkg("ts"), python: () => pkg("python"), mcp, errors };
for (const name of process.argv.length > 2 ? process.argv.slice(2) : Object.keys(parts)) {
  try { await parts[name](); } catch (e) { check(false, `${name} stopped`, String(e?.stack ?? e).slice(0, 400)); }
}
console.log(problems.length ? `\n${problems.length} problem(s):\n- ${problems.join("\n- ")}` : "\nA new customer gets through.");
process.exitCode = problems.length ? 1 : 0;
