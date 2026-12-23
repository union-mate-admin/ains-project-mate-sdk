// Verifies deliveries of Project Mate's outbound webhooks. The header is `X-ProjectMate-Signature: t=<unix>,v1=<hex>`:
// v1 is the HMAC-SHA256, with the webhook's `whsec_...` secret as the key, of `<unix>.<raw request body>`.

export type WebhookEventType =
  | "item.created"
  | "item.changed"
  | "item.status_changed"
  | "item.assigned"
  | "item.released"
  | "item.stale"
  | "item.removed"
  | "comment.created";

/** The JSON body of a delivery. `id` names the event: keep the ids you handled, because a delivery can arrive twice. */
export interface WebhookEvent {
  id: string;
  type: WebhookEventType;
  at: string;
  workspace: string;
  env?: "live" | "sandbox";
  item?: { id: string; key: string; project_id: string };
  actor?: string;
  actor_kind?: "agent" | "person";
  session?: string;
  data?: Record<string, unknown>;
}

export class WebhookSignatureError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "WebhookSignatureError";
  }
}

export interface VerifyWebhookOptions {
  /** The request body exactly as received, before any JSON parsing. */
  payload: string | Uint8Array;
  /** The `X-ProjectMate-Signature` header. */
  signature: string | null | undefined;
  /** The `whsec_...` secret returned once by `createWebhook`. */
  secret: string;
  /** How far the signed time may be from now, in seconds. Default 300. */
  toleranceSeconds?: number;
  /** The current time in milliseconds, for tests. */
  now?: () => number;
}

const HEADER = /^t=(\d{1,12}),v1=([0-9a-f]{64})$/;

async function subtle(): Promise<SubtleCrypto> {
  if (globalThis.crypto?.subtle) return globalThis.crypto.subtle;
  return (await import("node:crypto")).webcrypto.subtle as SubtleCrypto; // Node 18 has no global `crypto`
}

/** Checks a delivery's signature and age, and returns the parsed event. Throws `WebhookSignatureError` when either fails. */
export async function verifyWebhook(options: VerifyWebhookOptions): Promise<WebhookEvent> {
  const { payload, signature, secret, toleranceSeconds = 300, now = Date.now } = options;
  if (!secret) throw new WebhookSignatureError("The webhook secret is empty.");
  if (!Number.isFinite(toleranceSeconds) || toleranceSeconds < 0) throw new WebhookSignatureError("toleranceSeconds must be 0 or more.");
  const match = HEADER.exec(signature ?? "");
  if (!match) throw new WebhookSignatureError("The X-ProjectMate-Signature header is missing or malformed.");
  const [, time, hex] = match as unknown as [string, string, string];

  const enc = new TextEncoder();
  const body = typeof payload === "string" ? enc.encode(payload) : payload;
  const prefix = enc.encode(`${time}.`);
  const signed = new Uint8Array(prefix.length + body.length);
  signed.set(prefix);
  signed.set(body, prefix.length);
  const mac = Uint8Array.from(hex.match(/../g)!, (h) => parseInt(h, 16));

  const s = await subtle();
  const key = await s.importKey("raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["verify"]);
  // `verify` compares in constant time
  if (!(await s.verify("HMAC", key, mac, signed))) throw new WebhookSignatureError("The signature does not match the body.");
  if (Math.abs(now() / 1000 - Number(time)) > toleranceSeconds) throw new WebhookSignatureError("The delivery is outside the allowed time.");

  try {
    return JSON.parse(new TextDecoder().decode(body)) as WebhookEvent;
  } catch {
    throw new WebhookSignatureError("The signed body is not JSON.");
  }
}
