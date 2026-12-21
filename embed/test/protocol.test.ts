import { describe, expect, it } from "vitest";
import { cleanFilter, decodeToken, makeMsg, normOrigin, parseMsg, validateTheme, validColor, validId } from "../src/protocol";
import { sign, verify } from "./tokens";

const SECRET = "test-embed-secret-0123456789abcdef";
const EM = "trk_em_eyJ2IjoxLCJ0eXAiOiJlbSIsImFjYyI6ImFjY3RfMTIzIiwid3MiOiJkZWZhdWx0IiwiZW52IjoibGl2ZSIsImtpZCI6ImtleV9hYmMiLCJhY3QiOiJhbGljZSIsImFraW5kIjoicGVyc29uIiwicm8iOmZhbHNlLCJvcmciOiJodHRwczovL2FwcC5leGFtcGxlLmNvbSIsImVpZCI6ImUwMTIzNDU2Nzg5YWJjZGVmIiwiaWF0IjoxNzk3MDAwMDAwLCJleHAiOjE3OTcwMDAzMDAsImp0aSI6IjAxMjM0NTY3ODlhYmNkZWYwMTIzNDU2Nzg5YWJjZGVmIn0.Jbd2vaeWjHJPMl0wp584OEKjz-KXTDqBr5t0m6TF9vc";
const ES = "trk_es_eyJ2IjoxLCJ0eXAiOiJlcyIsImFjYyI6ImFjY3RfMTIzIiwid3MiOiJkZWZhdWx0IiwiZW52IjoibGl2ZSIsImtpZCI6ImtleV9hYmMiLCJhY3QiOiJhbGljZSIsImFraW5kIjoicGVyc29uIiwicm8iOnRydWUsIm9yZyI6Imh0dHBzOi8vYXBwLmV4YW1wbGUuY29tIiwiZWlkIjoiZTAxMjM0NTY3ODlhYmNkZWYiLCJpYXQiOjE3OTcwMDAwMTAsImV4cCI6MTc5NzAwMTgxMCwic2lkIjoiZmVkY2JhOTg3NjU0MzIxMGZlZGNiYTk4NzY1NDMyMTAifQ.7j-WZ2jaFwyBUfqNuDMv2YvW85pvi7YuTqYZfNTQzdg";

describe("contract token vectors", () => {
  it("both contract vectors verify with the fixed clock", () => {
    expect(verify("trk_em", EM, SECRET, 1797000100).ok).toBe(true);
    expect(verify("trk_es", ES, SECRET, 1797000100).ok).toBe(true);
  });
  it("flipping any character invalidates", () => {
    for (const [pre, t] of [["trk_em", EM], ["trk_es", ES]] as const) {
      for (const i of [pre.length + 3, t.length / 2 | 0, t.length - 2]) {
        const c = t[i] === "A" ? "B" : "A";
        expect(verify(pre, t.slice(0, i) + c + t.slice(i + 1), SECRET, 1797000100).ok).toBe(false);
      }
    }
  });
  it("wrong prefix, expired, future iat", () => {
    expect(verify("trk_es", EM, SECRET, 1797000100).ok).toBe(false);
    expect(verify("trk_em", EM, SECRET, 1797000300)).toEqual({ ok: false, detail: "token_expired" });
    expect(verify("trk_em", EM, SECRET, 1796999000).ok).toBe(false);
  });
  it("the app decodes org and eid without verifying", () => {
    expect(decodeToken(EM, "trk_em")).toMatchObject({ org: "https://app.example.com", eid: "e0123456789abcdef" });
    expect(decodeToken(EM, "trk_es")).toBeNull();
    expect(decodeToken("trk_em_nodot", "trk_em")).toBeNull();
    expect(decodeToken(sign("trk_em", { org: 1 }, SECRET), "trk_em")).toBeNull();
  });
});

describe("messages", () => {
  it("accepts only the namespaced, versioned shape", () => {
    expect(parseMsg(makeMsg("ready"))).not.toBeNull();
    for (const bad of [null, "x", [], {}, { ns: "other", v: 1, type: "ready" }, { ns: "ains-tracker", v: 2, type: "ready" }, { ns: "ains-tracker", v: 1 },
      { ns: "ains-tracker", v: 1, type: "x", payload: [] }, { ns: "ains-tracker", v: 1, type: "x", id: 5 }]) expect(parseMsg(bad)).toBeNull();
  });
  it("refuses over 64 KB", () => {
    expect(parseMsg(makeMsg("x", { a: "y".repeat(70_000) }))).toBeNull();
    expect(parseMsg(makeMsg("x", { a: "y".repeat(1000) }))).not.toBeNull();
  });
});

describe("theme validation", () => {
  it("keeps valid colours, lengths, fonts, density", () => {
    const r = validateTheme({ bg: "#fff", fg: "#112233", accent: "#11223344", surface: "rgb(1, 2, 3)", muted: "rgba(1,2,3,0.5)", radius: "8px", font_size: "14px", font: "mono", density: "compact" });
    expect(r.dropped).toEqual([]);
    expect(Object.keys(r.ok)).toHaveLength(9);
  });
  it("drops everything else", () => {
    const r = validateTheme({ bg: "url(javascript:alert(1))", fg: "red", accent: "#12", danger: "rgb(300,0,0)", warn: "#fff; background:red", radius: "65px", border: "expression(1)",
      font_size: "10px", font: "Comic Sans", density: "huge", color: "#fff", "--x": "1", ok: "rgba(1,2,3,2)" });
    expect(r.ok).toEqual({});
    expect(r.dropped.sort()).toEqual(["--x", "accent", "bg", "border", "color", "danger", "density", "fg", "font", "font_size", "ok", "radius", "warn"].sort());
  });
  it("accepts the edges: radius 0 and 64px, font_size 11 and 18", () => {
    expect(validateTheme({ radius: "0px" }).ok.radius).toBe("0px");
    expect(validateTheme({ radius: "64px" }).ok.radius).toBe("64px");
    expect(validateTheme({ font_size: "11px" }).ok.font_size).toBe("11px");
    expect(validateTheme({ font_size: "18px" }).ok.font_size).toBe("18px");
    expect(validateTheme({ font_size: "19px" }).ok.font_size).toBeUndefined();
  });
  it("rgb() takes spaces but no newlines or tabs", () => {
    expect(validColor("rgb(1, 2, 3)")).toBe(true);
    expect(validColor("rgb(\n1,2,3)")).toBe(false);
    expect(validColor("rgb(1,\t2,3)")).toBe(false);
    expect(validColor("rgba(1,2,3,\n0.5)")).toBe(false);
    expect(validColor("#fff\n")).toBe(false);
  });
  it("is safe for inherited keys and non-objects", () => {
    expect(validateTheme({ font: "constructor" }).ok).toEqual({});
    expect(validateTheme("x").dropped).toEqual(["theme"]);
    expect(validColor("#ggg")).toBe(false);
  });
});

describe("helpers", () => {
  it("ids: short, no slashes", () => {
    expect(validId("i-1_a:b.c")).toBe(true);
    for (const b of ["", "a/b", "a b", "x".repeat(65), "..%2f", 5, undefined]) expect(validId(b)).toBe(false);
  });
  it("normalises origins", () => {
    expect(normOrigin("https://app.example.com")).toBe("https://app.example.com");
    expect(normOrigin("https://App.example.com")).toBeNull();
    expect(normOrigin("https://app.example.com/path")).toBeNull();
    expect(normOrigin("javascript:alert(1)")).toBeNull();
  });
  it("cleans filters", () => {
    expect(cleanFilter({ status: "done", evil: "x", q: 5, tag: "" })).toEqual({ status: "done" });
  });
});
