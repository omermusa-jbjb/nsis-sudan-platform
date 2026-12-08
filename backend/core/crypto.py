"""
UUIDv7 generator & validator according to RFC 9562 (Davis et al., 2024)
and AES-256-GCM field-level encryption for sensitive PII fields (§5.8.1 & §5.8.6).
"""
import base64
import hashlib
import os
import secrets
import time
import uuid
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings
from django.db import models


def uuid7() -> uuid.UUID:
    """
    Generate a time-ordered UUIDv7 in accordance with IETF RFC 9562.
    - First 48 bits: unix_ts_ms (milliseconds since epoch)
    - 4 bits: version (0b0111 = 7)
    - 12 bits: rand_a
    - 2 bits: variant (0b10)
    - 62 bits: rand_b
    """
    nanoseconds = time.time_ns()
    unix_ts_ms = nanoseconds // 1_000_000
    rand_bits = secrets.randbits(74)
    rand_a = (rand_bits >> 62) & 0x0FFF
    rand_b = rand_bits & ((1 << 62) - 1)

    uuid_int = (unix_ts_ms & 0xFFFFFFFFFFFF) << 80
    uuid_int |= (0x7 << 76)
    uuid_int |= (rand_a << 64)
    uuid_int |= (0x2 << 62)
    uuid_int |= rand_b
    return uuid.UUID(int=uuid_int)


def extract_uuid7_timestamp_ms(val: uuid.UUID | str) -> int:
    """Extract the 48-bit millisecond Unix timestamp embedded in a UUIDv7."""
    u = uuid.UUID(str(val)) if not isinstance(val, uuid.UUID) else val
    return (u.int >> 80) & 0xFFFFFFFFFFFF


def is_valid_uuid7(val: uuid.UUID | str) -> bool:
    """Verify that a UUID conforms strictly to RFC 9562 version 7 and variant RFC 4122."""
    try:
        u = uuid.UUID(str(val)) if not isinstance(val, uuid.UUID) else val
        return u.version == 7 and u.variant == uuid.RFC_4122
    except (ValueError, AttributeError, TypeError):
        return False


def _get_aes_key() -> bytes:
    raw_key = getattr(settings, "FIELD_ENCRYPTION_KEY", settings.SECRET_KEY)
    return hashlib.sha256(str(raw_key).encode("utf-8")).digest()


def encrypt_value(plaintext: str) -> str:
    """Encrypt a sensitive string using AES-256-GCM (non-deterministic with 96-bit nonce)."""
    if plaintext is None or plaintext == "":
        return ""
    text = str(plaintext)
    if text.startswith("enc:v1:"):
        return text
    aesgcm = AESGCM(_get_aes_key())
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, text.encode("utf-8"), None)
    payload = base64.urlsafe_b64encode(nonce + ciphertext).decode("ascii")
    return f"enc:v1:{payload}"


def decrypt_value(token: str) -> str:
    """Decrypt an AES-256-GCM encrypted field value."""
    if token is None or token == "":
        return ""
    text = str(token)
    if not text.startswith("enc:v1:"):
        return text
    try:
        raw = base64.urlsafe_b64decode(text[7:].encode("ascii"))
        nonce, ciphertext = raw[:12], raw[12:]
        aesgcm = AESGCM(_get_aes_key())
        return aesgcm.decrypt(nonce, ciphertext, None).decode("utf-8")
    except Exception:
        return text


class EncryptedTextField(models.TextField):
    """
    Field-level AES-256-GCM encryption for sensitive fields:
    JobSeeker.full_name, JobSeeker.birth_year, JobSeeker.is_displaced (§5.8.2 & §5.8.6).
    """

    def get_prep_value(self, value):
        value = super().get_prep_value(value)
        if value is None or value == "":
            return value
        return encrypt_value(str(value))

    def from_db_value(self, value, expression, connection):
        if value is None or value == "":
            return value
        return decrypt_value(value)

    def to_python(self, value):
        if value is None or value == "":
            return value
        return decrypt_value(str(value))
