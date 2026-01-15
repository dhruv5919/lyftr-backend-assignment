import hmac
import hashlib
import os


def is_valid_signature(raw_body: bytes, provided_signature: str | None) -> bool:
    secret = os.getenv("WEBHOOK_SECRET")
    if not secret or not provided_signature:
        return False

    computed = hmac.new(
        key=secret.encode("utf-8"),
        msg=raw_body,
        digestmod=hashlib.sha256,
    ).hexdigest()

    # constant-time comparison
    return hmac.compare_digest(computed, provided_signature)
