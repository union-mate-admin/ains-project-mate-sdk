import unittest

from ains_project_mate import WebhookSignatureError, verify_webhook

# The same vector as ts/test/webhooks.test.ts; the service signs ``<unix>.<raw body>``.
BODY = '{"id":"evt_1","type":"item.created","note":"日本"}'
SIG = "t=1798000000,v1=1610673fe494dd7ab9fc2a10e94212c49b5c6f4f34767fd60328de95bc0b2c60"
NOW = 1798000000


class VerifyWebhookTest(unittest.TestCase):
    def test_genuine_delivery(self) -> None:
        for payload in (BODY, BODY.encode()):
            self.assertEqual(verify_webhook(payload, SIG, "whsec_test", now=NOW)["id"], "evt_1")
        self.assertEqual(verify_webhook(BODY, SIG, "whsec_test", now=NOW + 300)["id"], "evt_1")

    def test_refusals(self) -> None:
        for payload, sig, secret, now, tolerance in (
            (BODY + " ", SIG, "whsec_test", NOW, 300),
            (BODY, SIG.replace("t=1798000000", "t=1798000001"), "whsec_test", NOW, 300),
            (BODY, SIG, "whsec_other", NOW, 300),
            (BODY, SIG, "", NOW, 300),
            (BODY, None, "whsec_test", NOW, 300),
            (BODY, "sha256=1610673fe494dd7ab9fc2a10e94212c49b5c6f4f34767fd60328de95bc0b2c60", "whsec_test", NOW, 300),
            (BODY, SIG + "\n", "whsec_test", NOW, 300),
            (BODY, SIG, "whsec_test", NOW + 301, 300),
            (BODY, SIG, "whsec_test", NOW - 301, 300),
            (BODY, SIG, "whsec_test", NOW, float("nan")),
        ):
            with self.subTest(sig=sig, secret=secret, now=now), self.assertRaises(WebhookSignatureError):
                verify_webhook(payload, sig, secret, now=now, tolerance_seconds=tolerance)


if __name__ == "__main__":
    unittest.main()
