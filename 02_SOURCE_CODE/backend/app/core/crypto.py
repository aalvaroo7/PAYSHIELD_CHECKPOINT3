"""Encryption of IBANs at rest and fingerprints to compare them without decrypting.

Each stored value starts with the version of its format, so that a future key rotation can tell them apart.
"""

import base64
import binascii
import hashlib
import hmac
import os
import secrets
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

VERSION = "v1:"
NONCE_BYTES = 12
KEY_BYTES = 32


def load_key(name: str) -> bytes:
    """Read a key from the environment or, for local development, from KEYS_DIR, where it is created if missing.

    There is no default value: the repository is public, and losing a key means losing the data.
    """
    value = os.environ.get(name)
    if not value:
        directory = os.environ.get("KEYS_DIR")
        if not directory:
            raise RuntimeError(f"Define {name} (openssl rand -hex 32) o KEYS_DIR.")
        value = _read_or_create(Path(directory) / name.lower())
    try:
        key = bytes.fromhex(value.strip())
    except ValueError:
        key = b""
    if len(key) != KEY_BYTES:
        raise RuntimeError(f"{name} debe tener {KEY_BYTES * 2} caracteres hexadecimales.")
    return key


def _read_or_create(path: Path) -> str:
    if not path.exists():
        # Written apart and then linked: two processes starting at once end up with the same complete key.
        temporary = path.with_name(f"{path.name}.{secrets.token_hex(8)}")
        with open(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as file:
            file.write(secrets.token_hex(KEY_BYTES))
        try:
            os.link(temporary, path)
        except FileExistsError:
            pass
        finally:
            temporary.unlink()
    return path.read_text()


ENCRYPTION_KEY = load_key("IBAN_ENCRYPTION_KEY")
FINGERPRINT_KEY = load_key("IBAN_FINGERPRINT_KEY")
if ENCRYPTION_KEY == FINGERPRINT_KEY:
    raise RuntimeError("IBAN_ENCRYPTION_KEY e IBAN_FINGERPRINT_KEY deben ser distintas.")


def encrypt(value: str) -> str:
    """AES-256-GCM with a random nonce: encrypting the same value twice gives different results."""
    nonce = os.urandom(NONCE_BYTES)
    encrypted = AESGCM(ENCRYPTION_KEY).encrypt(nonce, value.encode(), VERSION.encode())
    return VERSION + base64.b64encode(nonce + encrypted).decode()


def decrypt(stored: str) -> str:
    if not stored.startswith(VERSION):
        raise ValueError("The stored value is not encrypted.")
    try:
        data = base64.b64decode(stored[len(VERSION) :], validate=True)
        return AESGCM(ENCRYPTION_KEY).decrypt(data[:NONCE_BYTES], data[NONCE_BYTES:], VERSION.encode()).decode()
    except (binascii.Error, InvalidTag) as error:
        raise ValueError("The stored value cannot be decrypted: it was altered or the key is not the same.") from error


def fingerprint(value: str) -> str:
    """HMAC-SHA-256 with its own key. A plain hash could be reversed by trying account numbers."""
    return hmac.new(FINGERPRINT_KEY, value.encode(), hashlib.sha256).hexdigest()
