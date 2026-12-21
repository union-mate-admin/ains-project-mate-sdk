// The postMessage protocol (contract section 4), shared by the SDK and the hosted app.
// Pure functions only: no DOM, no storage, so both sides and the tests use the same rules.

export const NS = "ains-tracker";
export const V = 1;
export const MAX_BYTES = 64 * 1024;

export const VIEWS = ["board", "list", "item", "map", "sessions"] as const;
export type View = (typeof VIEWS)[number];
export const isView = (v: unknown): v is View => typeof v === "string" && (VIEWS as readonly string[]).includes(v);

export const LOCALES = ["en", "ja"] as const;
export type Locale = (typeof LOCALES)[number];
export const isLocale = (v: unknown): v is Locale => v === "en" || v === "ja";

export interface Msg { ns: typeof NS; v: typeof V; type: string; id?: string; payload?: Record<string, unknown> }

/** Returns the message when `data` is a well-formed protocol message, else null (callers ignore null silently). */
export function parseMsg(data: unknown): Msg | null {
  if (!data || typeof data !== "object" || Array.isArray(data)) return null;
  const m = data as Record<string, unknown>;
  if (m.ns !== NS || m.v !== V || typeof m.type !== "string" || m.type.length === 0 || m.type.length > 40) return null;
  if (m.id !== undefined && (typeof m.id !== "string" || m.id.length > 64)) return null;
  if (m.payload !== undefined && (m.payload === null || typeof m.payload !== "object" || Array.isArray(m.payload))) return null;
  try { if (JSON.stringify(data).length > MAX_BYTES) return null; } catch { return null; }
  return data as Msg;
}

export const makeMsg = (type: string, payload?: Record<string, unknown>, id?: string): Msg => {
  const m: Msg = { ns: NS, v: V, type };
  if (id !== undefined) m.id = id;
  if (payload !== undefined) m.payload = payload;
  return m;
};

// ---- theme tokens ---------------------------------------------------------------------------------------------

export const COLOR_TOKENS = ["bg", "surface", "fg", "muted", "accent", "danger", "warn", "ok", "border"] as const;
export const FONT_STACKS: Record<string, string> = {
  system: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
  serif: "Georgia, 'Times New Roman', serif",
  mono: "ui-monospace, 'SF Mono', Menlo, Consolas, monospace",
};
export const THEME_TOKENS = [...COLOR_TOKENS, "radius", "font", "font_size", "density", "scheme"] as const;

const HEX = /^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$/;
const CH = "[ ]*(\\d{1,3})[ ]*";
const RGB = new RegExp(`^rgb\\(${CH},${CH},${CH}\\)$`);
const RGBA = new RegExp(`^rgba\\(${CH},${CH},${CH},[ ]*(0|1|0?\\.\\d{1,3}|1\\.0{1,3})[ ]*\\)$`);
const LEN = /^(\d{1,2}(?:\.\d{1,2})?)px$/;

export function validColor(v: unknown): v is string {
  if (typeof v !== "string" || v.length > 40) return false;
  if (HEX.test(v)) return true;
  const m = RGB.exec(v) ?? RGBA.exec(v);
  return !!m && [m[1], m[2], m[3]].every((n) => Number(n) <= 255);
}
const px = (v: unknown): number | null => {
  if (v === 0 || v === "0") return 0;
  if (typeof v !== "string") return null;
  const m = LEN.exec(v);
  return m ? Number(m[1]) : null;
};

export interface ThemeResult { ok: Record<string, string>; dropped: string[] }

/** Keeps only valid tokens; everything else (unknown names, bad values) is listed in `dropped`, never applied. */
export function validateTheme(theme: unknown): ThemeResult {
  const ok: Record<string, string> = {};
  const dropped: string[] = [];
  if (!theme || typeof theme !== "object" || Array.isArray(theme)) return { ok, dropped: theme === undefined ? [] : ["theme"] };
  for (const [k, v] of Object.entries(theme as Record<string, unknown>)) {
    if (!(THEME_TOKENS as readonly string[]).includes(k)) { dropped.push(k); continue; }
    let good = false;
    if ((COLOR_TOKENS as readonly string[]).includes(k)) good = validColor(v);
    else if (k === "radius") { const n = px(v); good = n !== null && n >= 0 && n <= 64; }
    else if (k === "font_size") { const n = px(v); good = n !== null && n >= 11 && n <= 18; }
    else if (k === "font") good = typeof v === "string" && Object.prototype.hasOwnProperty.call(FONT_STACKS, v);
    else if (k === "density") good = v === "compact" || v === "cozy";
    else if (k === "scheme") good = v === "light" || v === "dark" || v === "system";
    if (good) ok[k] = String(v); else dropped.push(k);
  }
  return { ok, dropped };
}

// ---- filters --------------------------------------------------------------------------------------------------

export const FILTER_KEYS = ["status", "priority", "tag", "assignee", "q", "project_id"] as const;
/** Only the known filter keys, only short strings. */
export function cleanFilter(f: unknown): Record<string, string> {
  const out: Record<string, string> = {};
  if (!f || typeof f !== "object") return out;
  for (const k of FILTER_KEYS) {
    const v = (f as Record<string, unknown>)[k];
    if (typeof v === "string" && v.length > 0 && v.length <= 200) out[k] = v;
  }
  return out;
}

// ---- origins and tokens ---------------------------------------------------------------------------------------

/** `scheme://host[:port]`, lowercase, no path; anything else is null. */
export function normOrigin(o: unknown): string | null {
  if (typeof o !== "string") return null;
  try {
    const u = new URL(o);
    if (u.protocol !== "https:" && u.protocol !== "http:") return null;
    return u.origin === o ? u.origin : null;
  } catch { return null; }
}

const b64uDecode = (s: string): string => {
  const p = s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4);
  const bin = atob(p);
  return new TextDecoder().decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
};

export interface TokenClaims { org: string; eid: string; exp: number; iat: number; typ: string }
/** Decodes a `trk_em`/`trk_es` token WITHOUT verifying it (the server verifies). Null when malformed. */
export function decodeToken(t: unknown, prefix: "trk_em" | "trk_es"): TokenClaims | null {
  if (typeof t !== "string" || t.length > 4096 || !t.startsWith(prefix + "_")) return null;
  const rest = t.slice(prefix.length + 1);
  const dot = rest.indexOf(".");
  if (dot < 1) return null;
  try {
    const p = JSON.parse(b64uDecode(rest.slice(0, dot))) as Record<string, unknown>;
    if (typeof p.org !== "string" || typeof p.eid !== "string" || typeof p.exp !== "number" || typeof p.iat !== "number") return null;
    return { org: p.org, eid: p.eid, exp: p.exp, iat: p.iat, typ: String(p.typ) };
  } catch { return null; }
}

/** Item and project ids as the service writes them: short, no slashes or spaces. */
export const validId = (v: unknown): v is string => typeof v === "string" && /^[A-Za-z0-9._:-]{1,64}$/.test(v);
