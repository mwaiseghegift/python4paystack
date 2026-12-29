"""Checks that a webhook event really came from Paystack.

Pass the request body as the bytes that arrived, before any JSON parsing.
https://paystack.com/docs/payments/webhooks/
"""

import hashlib
import hmac
import re
import time

TOLERANCE_SECONDS = 300


def _digest(secret, message):
    return hmac.new(secret.encode(), message, hashlib.sha512).hexdigest()


def _matches(expected, signature):
    # compare_digest refuses text that is not ASCII, so the format is checked first.
    return bool(re.fullmatch(r"[0-9a-f]{128}", signature)) and hmac.compare_digest(expected, signature)


def verify_signature(body, header, signing_secret, now=None):
    """
    Checks the Paystack-Signature header. Returns True if the event is genuine

    args:
    body -- the raw request body, in bytes
    header -- the value of the Paystack-Signature header
    signing_secret -- the webhook signing secret (whsec_...) from the dashboard
    now -- the current Unix time (Optional, for tests)
    """
    if not header or not signing_secret:
        return False

    sent_at, signatures = None, []
    for part in header.split(","):
        name, _, value = part.strip().partition("=")
        if name == "t":
            if sent_at is not None or not re.fullmatch(r"[0-9]{1,15}", value):
                return False
            sent_at = value
        elif name == "v1":
            signatures.append(value.partition(":")[2])

    if sent_at is None:
        return False
    if abs((time.time() if now is None else now) - int(sent_at)) > TOLERANCE_SECONDS:
        return False

    expected = _digest(signing_secret, sent_at.encode() + b"." + body)
    return any(_matches(expected, signature) for signature in signatures)


def verify_legacy_signature(body, header, secret_key):
    """
    Checks the older x-paystack-signature header, which is signed with the secret key.
    It carries no time, so it cannot tell a repeated event from a new one

    args:
    body -- the raw request body, in bytes
    header -- the value of the x-paystack-signature header
    secret_key -- the secret key (sk_...) of the integration
    """
    if not header or not secret_key:
        return False
    return _matches(_digest(secret_key, body), header.strip())
