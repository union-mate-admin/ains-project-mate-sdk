import { test } from "node:test";
import assert from "node:assert/strict";
import { verifyWebhook, WebhookSignatureError } from "../src/index.ts";

// The same vector as python/tests/test_webhooks.py; the service signs `<unix>.<raw body>`.
const body = '{"id":"evt_1","type":"item.created","note":"日本"}';
const good = {
  payload: body,
  signature: "t=1798000000,v1=1610673fe494dd7ab9fc2a10e94212c49b5c6f4f34767fd60328de95bc0b2c60",
  secret: "whsec_test",
  now: () => 1798000000_000,
};

test("a genuine delivery is accepted, as text or bytes, and returns the event", async () => {
  assert.equal((await verifyWebhook(good)).id, "evt_1");
  assert.equal((await verifyWebhook({ ...good, payload: new TextEncoder().encode(body) })).type, "item.created");
  assert.equal((await verifyWebhook({ ...good, now: () => 1798000300_000 })).id, "evt_1");
});

test("a changed body, time, secret or header, an old delivery and an empty secret are refused", async () => {
  const bad = [
    { ...good, payload: body + " " },
    { ...good, signature: good.signature.replace("t=1798000000", "t=1798000001") },
    { ...good, secret: "whsec_other" },
    { ...good, secret: "" },
    { ...good, signature: undefined },
    { ...good, signature: "sha256=1610673fe494dd7ab9fc2a10e94212c49b5c6f4f34767fd60328de95bc0b2c60" },
    { ...good, signature: good.signature + "\n" },
    { ...good, now: () => 1798000301_000 },
    { ...good, now: () => 1797999699_000 },
    { ...good, toleranceSeconds: NaN },
  ];
  for (const b of bad) await assert.rejects(verifyWebhook(b), WebhookSignatureError);
});
