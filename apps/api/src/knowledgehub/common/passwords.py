"""Password hashing with scrypt from the standard library."""

import hashlib
import hmac
import secrets

from knowledgehub.common.errors import Invalid

_COST, _BLOCK, _PARALLEL = 2**14, 8, 1
MIN_LENGTH = 8


def hash_password(password: str) -> str:
    if not MIN_LENGTH <= len(password) <= 128:
        raise Invalid(f"Mật khẩu dài từ {MIN_LENGTH} đến 128 ký tự")
    salt = secrets.token_bytes(16)
    return f"{salt.hex()}${_derive(password, salt).hex()}"


def check_password(password: str, stored: str) -> bool:
    salt, _, expected = stored.partition("$")
    return hmac.compare_digest(_derive(password, bytes.fromhex(salt)).hex(), expected)


def _derive(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=_COST, r=_BLOCK, p=_PARALLEL)
