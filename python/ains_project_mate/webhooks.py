"""Verifies deliveries of Project Mate's outbound webhooks.

The header is ``X-ProjectMate-Signature: t=<unix>,v1=<hex>``: ``v1`` is the HMAC-SHA256, with the webhook's
``whsec_...`` secret as the key, of ``<unix>.<raw request body>``.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import time
from typing import Any

_HEADER = re.compile(r"\At=([0-9]{1,12}),v1=([0-9a-f]{64})\Z")


class WebhookSignatureError(ValueError):
    """The delivery is not signed by Project Mate with this secret, or is too old."""


def verify_webhook(
    payload: bytes | str,
    signature: str | None,
    secret: str,
    *,
    tolerance_seconds: float = 300,
    now: float | None = None,
) -> dict[str, Any]:
    """Checks a delivery's signature and age, and returns the parsed event.

    ``payload`` is the request body exactly as received, before any JSON parsing. The event's ``id`` names it:
    keep the ids you handled, because a delivery can arrive twice.
    """
    if not secret:
        raise WebhookSignatureError("The webhook secret is empty.")
    if not tolerance_seconds >= 0:
        raise WebhookSignatureError("tolerance_seconds must be 0 or more.")
    match = _HEADER.match(signature or "")
    if not match:
        raise WebhookSignatureError("The X-ProjectMate-Signature header is missing or malformed.")
    body = payload.encode() if isinstance(payload, str) else bytes(payload)
    expected = hmac.new(secret.encode(), match[1].encode() + b"." + body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, match[2]):
        raise WebhookSignatureError("The signature does not match the body.")
    if abs((time.time() if now is None else now) - int(match[1])) > tolerance_seconds:
        raise WebhookSignatureError("The delivery is outside the allowed time.")
    try:
        event = json.loads(body)
    except ValueError as exc:
        raise WebhookSignatureError("The signed body is not JSON.") from exc
    if not isinstance(event, dict):
        raise WebhookSignatureError("The signed body is not an event.")
    return event
