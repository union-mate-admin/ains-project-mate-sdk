import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const pkg = JSON.parse(readFileSync(new URL("../package.json", import.meta.url), "utf8"));
const NAMES = ["Action", "AuthStatus", "BoardEmbed", "EmbedEvent", "HostEvent", "ItemEmbed", "ListEmbed", "MapEmbed", "SessionsEmbed",
  "embedBoard", "embedItem", "embedList", "embedMap", "embedSessions", "init", "login", "logout"];

test("both builds offer exactly the documented names", async () => {
  assert.deepEqual(Object.keys(await import("ains-project-mate-embed")).sort(), NAMES);
  const page = { URL, URLSearchParams };
  vm.runInNewContext(readFileSync(new URL("../dist/tracker-embed.min.js", import.meta.url), "utf8") + ";globalThis.out = TrackerEmbed", page);
  assert.deepEqual(Object.keys(page.out).sort(), NAMES);
});
test("the React file offers its components and shares the main file's state", async () => {
  assert.deepEqual(Object.keys(await import("ains-project-mate-embed/react")).sort(), ["BoardEmbed", "ItemEmbed", "ListEmbed", "MapEmbed", "SessionsEmbed", "useEmbedRef"]);
  assert.match(readFileSync(new URL("../dist/react.esm.js", import.meta.url), "utf8"), /from"\.\/tracker-embed\.esm\.js"/);
});
test("wrong settings are refused before anything is shown", async () => {
  const { init, BoardEmbed } = await import("ains-project-mate-embed");
  const ok = { host: "https://api.example.com", embedId: "e0123456789abcdef", getAuthToken: async () => "t" };
  assert.throws(() => new BoardEmbed("#x").render(), /init/);
  assert.throws(() => init({ ...ok, host: "http://api.example.com" }), /https/);
  assert.throws(() => init({ ...ok, embedId: "x" }), /embedId/);
  assert.throws(() => init({ ...ok, getAuthToken: undefined }), /getAuthToken/);
  assert.equal(typeof init(ok).on, "function");
});
test("the package ships no source and is not under an open licence", () => {
  assert.equal(pkg.license, "SEE LICENSE IN LICENSE");
  assert.ok(pkg.files.every((f) => !/src|\.map$/.test(f)));
});
