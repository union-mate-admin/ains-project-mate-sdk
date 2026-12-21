// Token wire form of the product contract section 2: `<prefix>_<P>.<S>`, S = HMAC-SHA256(secret, "<prefix>." + P).
import { createHmac, timingSafeEqual } from "node:crypto";

const b64u = (b: Buffer | string) => Buffer.from(b).toString("base64url");

export function sign(prefix: "trk_em" | "trk_es", payload: Record<string, unknown>, secret: string): string {
  const p = b64u(JSON.stringify(payload));
  return `${prefix}_${p}.${b64u(createHmac("sha256", secret).update(`${prefix}.${p}`).digest())}`;
}

export type Verified = { ok: true; payload: Record<string, any> } | { ok: false; detail: "token_invalid" | "token_expired" };

export function verify(prefix: "trk_em" | "trk_es", token: string, secret: string, nowSec: number): Verified {
  const bad = { ok: false, detail: "token_invalid" } as const;
  if (typeof token !== "string" || !token.startsWith(prefix + "_") || token.length > 4096) return bad;
  const rest = token.slice(prefix.length + 1), dot = rest.indexOf(".");
  if (dot < 1) return bad;
  const p = rest.slice(0, dot), s = rest.slice(dot + 1);
  const want = createHmac("sha256", secret).update(`${prefix}.${p}`).digest();
  let got: Buffer;
  try { got = Buffer.from(s, "base64url"); } catch { return bad; }
  if (got.length !== want.length || !timingSafeEqual(got, want)) return bad;
  let payload: Record<string, any>;
  try { payload = JSON.parse(Buffer.from(p, "base64url").toString("utf8")); } catch { return bad; }
  if (payload.v !== 1 || payload.typ !== (prefix === "trk_em" ? "em" : "es")) return bad;
  if (typeof payload.exp !== "number" || typeof payload.iat !== "number") return bad;
  if (payload.exp <= nowSec) return { ok: false, detail: "token_expired" };
  if (payload.iat > nowSec + 60) return bad;
  return { ok: true, payload };
}
