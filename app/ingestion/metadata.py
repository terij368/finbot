"""Create stable metadata for an uploaded financial document."""

import hashlib


def content_hash(pdf_bytes: bytes) -> str:
    """Return a SHA-256 fingerprint for the uploaded PDF bytes."""
    return hashlib.sha256(pdf_bytes).hexdigest()
