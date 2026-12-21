import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { embedBoard, embedItem, init } from "../src/index";
import { makeMsg } from "../src/protocol";

const HOST = "https://tracker.example.com";
const EID = "e0123456789abcdef";
let el: HTMLElement;

function frameOf(): HTMLIFrameElement { return el.querySelector("iframe")!; }
function fromFrame(f: HTMLIFrameElement, data: unknown, origin = HOST) {
  window.dispatchEvent(new MessageEvent("message", { data, origin, source: f.contentWindow }));
}
function spy(f: HTMLIFrameElement) { const s = vi.fn(); (f.contentWindow as any).postMessage = s; return s; }

beforeEach(() => { document.body.innerHTML = ""; el = document.createElement("div"); document.body.appendChild(el); });
afterEach(() => { vi.restoreAllMocks(); });

describe("init", () => {
  it("rejects bad input", () => {
    expect(() => init({ host: "http://evil.example.com", embedId: EID, getAuthToken: async () => "x" })).toThrow();
    expect(() => init({ host: "nonsense", embedId: EID, getAuthToken: async () => "x" })).toThrow();
    expect(() => init({ host: HOST, embedId: "nope", getAuthToken: async () => "x" })).toThrow();
    expect(() => init({ host: HOST, embedId: EID } as any)).toThrow();
  });
  it("refuses a host equal to the page's own origin (the frame could drop its sandbox)", () => {
    expect(() => init({ host: window.location.origin, embedId: EID, getAuthToken: async () => "x" })).toThrow(/own origin/);
  });
  it("rejects an item id that is not an id", () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => "t" });
    expect(() => embedItem(el, { itemId: "../x" })).toThrow();
    expect(() => embedItem(el, { itemId: "x".repeat(65) })).toThrow();
  });
  it("allows http only for localhost", () => {
    expect(() => init({ host: "http://localhost:4560", embedId: EID, getAuthToken: async () => "x" })).not.toThrow();
  });
});

describe("iframe", () => {
  it("is created with the contract attributes", () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => "t" });
    embedBoard(el);
    const f = frameOf();
    expect(f.getAttribute("sandbox")).toBe("allow-scripts allow-same-origin allow-popups allow-forms");
    expect(f.getAttribute("referrerpolicy")).toBe("strict-origin-when-cross-origin");
    expect(f.getAttribute("allow")).toBe("");
    expect(f.getAttribute("title")).toBeTruthy();
    expect(f.src).toBe(`${HOST}/tracker/embed/e/${EID}/board`);
  });
  it("item embed carries the id in the query", () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => "t" });
    embedItem(el, { itemId: "a:b" });
    expect(frameOf().src).toBe(`${HOST}/tracker/embed/e/${EID}/item?item=a%3Ab`);
  });
});

describe("messages in", () => {
  it("calls getAuthToken on ready and sends auth only to the embed origin", async () => {
    const get = vi.fn(async () => "trk_em_tok");
    init({ host: HOST, embedId: EID, getAuthToken: get });
    embedBoard(el);
    const f = frameOf(), post = spy(f);
    fromFrame(f, makeMsg("ready"));
    await vi.waitFor(() => expect(post).toHaveBeenCalledWith(expect.objectContaining({ type: "auth", payload: { token: "trk_em_tok" } }), HOST));
    for (const c of post.mock.calls) expect(c[1]).toBe(HOST);
    expect(get).toHaveBeenCalledTimes(1);
  });
  it("dedupes concurrent token requests", async () => {
    let n = 0, release!: (t: string) => void;
    init({ host: HOST, embedId: EID, getAuthToken: () => { n++; return new Promise((r) => { release = r; }); } });
    embedBoard(el);
    const f = frameOf(); spy(f);
    fromFrame(f, makeMsg("ready"));
    fromFrame(f, makeMsg("token_needed")); fromFrame(f, makeMsg("token_needed"));
    expect(n).toBe(1);
    release("trk_em_x");
    await Promise.resolve();
  });
  it("asks again on token_needed after the first is done", async () => {
    const get = vi.fn(async () => "trk_em_tok");
    init({ host: HOST, embedId: EID, getAuthToken: get });
    embedBoard(el);
    const f = frameOf(), post = spy(f);
    fromFrame(f, makeMsg("ready"));
    await vi.waitFor(() => expect(post).toHaveBeenCalled());
    await new Promise((r) => setTimeout(r, 5));
    fromFrame(f, makeMsg("token_needed"));
    await vi.waitFor(() => expect(get).toHaveBeenCalledTimes(2));
  });
  it("ignores a foreign origin, a foreign window and malformed messages", async () => {
    const get = vi.fn(async () => "t");
    init({ host: HOST, embedId: EID, getAuthToken: get });
    const h = embedBoard(el), cb = vi.fn();
    h.on("loaded", cb);
    const f = frameOf(); spy(f);
    fromFrame(f, makeMsg("ready"), "https://evil.example.com");
    window.dispatchEvent(new MessageEvent("message", { data: makeMsg("ready"), origin: HOST, source: window }));
    window.dispatchEvent(new MessageEvent("message", { data: makeMsg("loaded", { view: "board" }), origin: HOST, source: null }));
    fromFrame(f, { ns: "x", v: 1, type: "loaded" });
    fromFrame(f, "loaded");
    fromFrame(f, makeMsg("loaded", { view: "board" }), "https://evil.example.com");
    await Promise.resolve();
    expect(get).not.toHaveBeenCalled();
    expect(cb).not.toHaveBeenCalled();
  });
  it("delivers events, and a throwing callback does not break the others", () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => "t" });
    const h = embedBoard(el), good = vi.fn();
    h.on("item_selected", () => { throw new Error("buyer bug"); }).on("item_selected", good);
    fromFrame(frameOf(), makeMsg("item_selected", { id: "i1" }));
    expect(good).toHaveBeenCalledWith({ id: "i1" });
  });
  it("off removes a callback", () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => "t" });
    const h = embedBoard(el), cb = vi.fn();
    h.on("loaded", cb).off("loaded", cb);
    fromFrame(frameOf(), makeMsg("loaded", { view: "board" }));
    expect(cb).not.toHaveBeenCalled();
  });
  it("resize grows the frame only with autoHeight", () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => "t" });
    embedBoard(el, { autoHeight: true });
    fromFrame(frameOf(), makeMsg("resize", { height: 321.2 }));
    expect(frameOf().style.height).toBe("322px");
    fromFrame(frameOf(), makeMsg("resize", { height: -5 }));
    fromFrame(frameOf(), makeMsg("resize", { height: 1e9 }));
    expect(frameOf().style.height).toBe("322px");
  });
  it("reports a token failure as an error event, and stops a loop", async () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => { throw new Error("down"); } });
    const h = embedBoard(el), errs: any[] = [];
    h.on("error", (e) => errs.push(e));
    const f = frameOf(); spy(f);
    for (let i = 0; i < 8; i++) { fromFrame(f, makeMsg("token_needed")); await new Promise((r) => setTimeout(r, 2)); }
    expect(errs.some((e) => e.code === "auth_failed")).toBe(true);
    expect(errs.some((e) => e.code === "auth_loop")).toBe(true);
  });
});

describe("commands out", () => {
  it("queues until ready, validates, and never forwards init", async () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => "t", theme: { bg: "#fff", radius: "999px" } as any });
    const h = embedBoard(el), f = frameOf(), post = spy(f);
    h.trigger("navigate", { view: "list" });
    h.trigger("navigate", { view: "evil" });
    h.trigger("init" as any, { theme: { bg: "red" } });
    h.trigger("filter", { status: "done", junk: "x" });
    h.trigger("nope" as any, {});
    expect(post).not.toHaveBeenCalled();
    fromFrame(f, makeMsg("ready"));
    await vi.waitFor(() => expect(post.mock.calls.length).toBeGreaterThanOrEqual(4));
    const types = post.mock.calls.map((c) => c[0].type);
    expect(types).toEqual(["init", "navigate", "filter"].length === 3 ? expect.arrayContaining(["auth", "init", "navigate", "filter"]) : []);
    expect(types.filter((t: string) => t === "init")).toHaveLength(1); // only the SDK's own init
    const init_ = post.mock.calls.find((c) => c[0].type === "init")![0];
    expect(init_.payload.theme).toEqual({ bg: "#fff" }); // radius 999px dropped before sending
    expect(post.mock.calls.find((c) => c[0].type === "filter")![0].payload).toEqual({ status: "done" });
  });
  it("destroy removes the frame and stops listening", () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => "t" });
    const h = embedBoard(el), cb = vi.fn(), f = frameOf();
    h.on("loaded", cb);
    h.destroy();
    expect(el.querySelector("iframe")).toBeNull();
    window.dispatchEvent(new MessageEvent("message", { data: makeMsg("loaded", {}), origin: HOST, source: f.contentWindow }));
    expect(cb).not.toHaveBeenCalled();
  });
  it("v2 live theme and locale commands validate and send without remounting, and sessions view navigates", async () => {
    init({ host: HOST, embedId: EID, getAuthToken: async () => "t", locale: "ja", theme: { scheme: "light" } });
    const h = embedBoard(el), f = frameOf(), post = spy(f);
    const errs: any[] = [];
    h.on("error", (e) => errs.push(e));
    fromFrame(f, makeMsg("ready"));
    await vi.waitFor(() => expect(post.mock.calls.length).toBeGreaterThanOrEqual(2));
    const initMsg = post.mock.calls.find((c) => c[0].type === "init")![0];
    expect(initMsg.payload.theme).toEqual({ scheme: "light" });
    expect(initMsg.payload.options.locale).toBe("ja");
    h.trigger("theme", { scheme: "dark", radius: "999px" });
    h.trigger("locale", { locale: "en" });
    h.trigger("locale", { locale: "xx" });
    h.trigger("navigate", { view: "sessions" });
    expect(errs.some((e) => e.code === "theme_dropped" && e.detail === "radius")).toBe(true);
    expect(post.mock.calls.find((c) => c[0].type === "theme")![0].payload).toEqual({ scheme: "dark" });
    expect(post.mock.calls.filter((c) => c[0].type === "locale").map((c) => c[0].payload)).toEqual([{ locale: "en" }]);
    expect(post.mock.calls.find((c) => c[0].type === "navigate")![0].payload).toEqual({ view: "sessions" });
  });
});
