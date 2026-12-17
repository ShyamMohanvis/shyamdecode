"""
Security module for Meta Webhook signature verification and data sanitization.
"""

import hmac
import hashlib
import logging

logger = logging.getLogger("automation.security")


def verify_signature(payload_bytes: bytes, signature_header: str | None, app_secret: str | None) -> bool:
    """
    Verify incoming Meta webhook X-Hub-Signature-256 header.
    
    Args:
        payload_bytes: Raw bytes of the request body.
        signature_header: The X-Hub-Signature-256 header value (e.g. 'sha256=abcdef...').
        app_secret: The Meta App Secret.
        
    Returns:
        bool: True if signature is valid or if secret is not configured in development,
              False if invalid or header missing when secret is present.
    """
    if not app_secret:
        logger.warning("META_APP_SECRET is not configured. Webhook signature verification skipped in dev mode.")
        return True

    if not signature_header:
        logger.warning("Missing X-Hub-Signature-256 header when META_APP_SECRET is configured.")
        return False

    if not signature_header.startswith("sha256="):
        logger.warning("Malformed X-Hub-Signature-256 header. Expected prefix 'sha256='.")
        return False

    received_sig = signature_header[len("sha256="):].strip()
    expected_sig = hmac.new(
        app_secret.encode("utf-8"),
        payload_bytes,
        hashlib.sha256
    ).hexdigest()

    is_valid = hmac.compare_digest(expected_sig, received_sig)
    if not is_valid:
        logger.warning("X-Hub-Signature-256 mismatch: received and expected signatures do not match.")
    return is_valid


def mask_token(token: str | None) -> str:
    """Mask sensitive tokens for safe logging."""
    if not token or len(token) < 8:
        return "***"
    return f"{token[:4]}...{token[-4:]}"
