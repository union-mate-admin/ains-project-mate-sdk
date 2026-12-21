// @ains/tracker-embed: the buyer SDK. Zero dependencies. Talks to the hosted embed app through postMessage only.
import { cleanFilter, isLocale, isView, makeMsg, parseMsg, validateTheme, validId, type Locale, type View } from "./protocol";

export type EventType = "loaded" | "item_selected" | "item_changed" | "resize" | "error";
export type CommandType = "navigate" | "filter" | "refresh" | "theme" | "locale" | "init";
export interface ThemeTokens {
  bg?: string; surface?: string; fg?: string; muted?: string; accent?: string; danger?: string; warn?: string; ok?: string;
  border?: string; radius?: string; font?: "system" | "serif" | "mono"; font_size?: string; density?: "compact" | "cozy";
  scheme?: "light" | "dark" | "system";
}
export interface InitConfig {
  /** Origin the embed is served from, such as "https://api.example.com". */
  host: string;
  embedId: string;
  /** Returns a fresh single-use token minted by YOUR server. Called on ready and whenever the embed asks again. */
  getAuthToken: () => Promise<string>;
  theme?: ThemeTokens;
  locale?: Locale;
}
export interface EmbedOptions {
  theme?: ThemeTokens;
  locale?: Locale;
  filter?: { status?: string; priority?: string; tag?: string; assignee?: string; q?: string; project_id?: string };
  projectId?: string;
  /** Let the iframe grow to its content (default false: the iframe fills its element). */
  autoHeight?: boolean;
  title?: string;
}
export interface Handle {
  on(type: EventType, cb: (payload: any) => void): Handle;
  off(type: EventType, cb: (payload: any) => void): Handle;
  trigger(type: CommandType, payload?: Record<string, unknown>): void;
  destroy(): void;
}

interface Cfg { origin: string; embedId: string; getAuthToken: () => Promise<string>; theme?: ThemeTokens; locale?: Locale }
let cfg: Cfg | null = null;

const LOCAL = /^(localhost|127\.0\.0\.1|\[::1\])$/;
const EVENTS = ["loaded", "item_selected", "item_changed", "resize", "error"];
const COMMANDS = ["navigate", "filter", "refresh", "theme", "locale", "init"];

export function init(c: InitConfig): void {
  if (!c || typeof c.getAuthToken !== "function") throw new Error("getAuthToken is required");
  if (!/^e[0-9a-f]{16}$/.test(String(c.embedId))) throw new Error("embedId looks wrong");
  let u: URL;
  try { u = new URL(c.host); } catch { throw new Error("host is not a URL"); }
  if (u.protocol !== "https:" && !(u.protocol === "http:" && LOCAL.test(u.hostname))) throw new Error("host must be https");
  const here = (globalThis as { location?: { origin?: string } }).location?.origin;
  if (here && u.origin === here) throw new Error("host must not be the page's own origin (the frame could drop its sandbox)");
  cfg = { origin: u.origin, embedId: c.embedId, getAuthToken: c.getAuthToken, theme: c.theme, locale: c.locale };
}

function embed(view: View, el: HTMLElement, opts: EmbedOptions & { itemId?: string } = {}): Handle {
  if (!cfg) throw new Error("call init() first");
  if (!el || typeof el.appendChild !== "function") throw new Error("element is required");
  const { origin, embedId, getAuthToken } = cfg;
  const doc = el.ownerDocument, win = doc.defaultView as Window;
  const frame = doc.createElement("iframe");
  if (opts.itemId !== undefined && !validId(opts.itemId)) throw new Error("itemId looks wrong");
  const q = view === "item" && opts.itemId ? `?item=${encodeURIComponent(opts.itemId)}` : "";
  frame.src = `${origin}/tracker/embed/e/${embedId}/${view}${q}`;
  frame.setAttribute("sandbox", "allow-scripts allow-same-origin allow-popups allow-forms");
  frame.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
  frame.setAttribute("allow", "");
  frame.setAttribute("title", opts.title ?? "Tracker");
  frame.style.cssText = "border:0;width:100%;height:100%;display:block;color-scheme:normal";
  const listeners = new Map<string, Set<(p: any) => void>>();
  const queue: Array<Record<string, unknown>> = [];
  let ready = false, dead = false, pending: Promise<string> | null = null;
  const asks: number[] = [];

  const post = (m: ReturnType<typeof makeMsg>) => { frame.contentWindow?.postMessage(m, origin); };
  const emit = (type: string, payload: unknown) => { for (const cb of [...(listeners.get(type) ?? [])]) { try { cb(payload); } catch { /* a buyer callback must not break the SDK */ } } };

  const theme = (extra?: ThemeTokens) => {
    const r = validateTheme({ ...(cfg?.theme ?? {}), ...(opts.theme ?? {}), ...(extra ?? {}) });
    if (r.dropped.length) emit("error", { code: "theme_dropped", detail: r.dropped.join(",") });
    return r.ok;
  };

  function sendAuth(): Promise<boolean> {
    if (dead) return Promise.resolve(false);
    if (pending) return pending.then((t) => !!t); // dedupe concurrent calls
    const now = Date.now();
    while (asks.length && now - asks[0] > 10_000) asks.shift();
    if (asks.length >= 6) { emit("error", { code: "auth_loop" }); return Promise.resolve(false); }
    asks.push(now);
    let call: Promise<string>;
    try { call = Promise.resolve(getAuthToken()); } catch (e) { call = Promise.reject(e); }
    pending = call.then(
      (t) => { pending = null; if (!dead && typeof t === "string" && t.length > 0 && t.length < 4096) { post(makeMsg("auth", { token: t })); return t; } if (!dead) emit("error", { code: "auth_failed" }); return ""; },
      () => { pending = null; if (!dead) emit("error", { code: "auth_failed" }); return ""; },
    );
    return pending.then((t) => !!t);
  }

  function onMessage(e: MessageEvent): void {
    if (dead || e.source !== frame.contentWindow || e.origin !== origin) return; // foreign: ignored
    const m = parseMsg(e.data);
    if (!m) return;
    const p = m.payload ?? {};
    if (m.type === "ready") {
      // the iframe takes commands only after it has verified our origin through `auth`, so init and queued commands follow it
      ready = true;
      void sendAuth().then((ok) => {
        if (!ok || dead) return;
        const loc = opts.locale ?? cfg?.locale;
        post(makeMsg("init", { theme: theme(), view, options: { ...(opts.filter ? { filter: cleanFilter(opts.filter) } : {}), ...(opts.projectId ? { project_id: opts.projectId } : {}), ...(opts.itemId ? { item_id: opts.itemId } : {}), ...(isLocale(loc) ? { locale: loc } : {}) } }));
        for (const q2 of queue.splice(0)) post(q2 as any);
      });
    } else if (m.type === "token_needed") sendAuth();
    else if (EVENTS.includes(m.type)) {
      if (m.type === "resize" && opts.autoHeight && typeof p.height === "number" && p.height >= 0 && p.height < 20000) frame.style.height = `${Math.ceil(p.height)}px`;
      emit(m.type, p);
    }
  }
  win.addEventListener("message", onMessage);
  el.appendChild(frame);

  const h: Handle = {
    on(t, cb) { let s = listeners.get(t); if (!s) listeners.set(t, (s = new Set())); s.add(cb); return h; },
    off(t, cb) { listeners.get(t)?.delete(cb); return h; },
    trigger(t, payload = {}) {
      if (dead || !COMMANDS.includes(t) || t === "init") return;
      let pl: Record<string, unknown> = payload;
      if (t === "navigate") { if (!isView(payload.view)) return; pl = { view: payload.view, ...(validId(payload.item_id) ? { item_id: payload.item_id } : {}), ...(validId(payload.project_id) ? { project_id: payload.project_id } : {}) }; }
      if (t === "filter") pl = cleanFilter(payload);
      if (t === "refresh") pl = {};
      if (t === "theme") {
        const r = validateTheme(payload);
        if (r.dropped.length) emit("error", { code: "theme_dropped", detail: r.dropped.join(",") });
        pl = r.ok;
      }
      if (t === "locale") {
        if (!isLocale(payload.locale)) return;
        pl = { locale: payload.locale };
      }
      const msg = makeMsg(t, pl);
      if (ready) post(msg); else queue.push(msg as any);
    },
    destroy() { dead = true; win.removeEventListener("message", onMessage); listeners.clear(); frame.remove(); },
  };
  return h;
}

export const embedBoard = (el: HTMLElement, o?: EmbedOptions): Handle => embed("board", el, o);
export const embedList = (el: HTMLElement, o?: EmbedOptions): Handle => embed("list", el, o);
export const embedItem = (el: HTMLElement, o: EmbedOptions & { itemId: string }): Handle => embed("item", el, o);
export const embedMap = (el: HTMLElement, o?: EmbedOptions): Handle => embed("map", el, o);
export const embedSessions = (el: HTMLElement, o?: EmbedOptions): Handle => embed("sessions", el, o);
