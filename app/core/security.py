import hashlib
import secrets

import bcrypt


def _prehash(password: str) -> bytes:
    # bcrypt hard-limits input to 72 bytes (Blowfish cipher constraint).
    # SHA-256 the password first so any length works — output is always 64 hex chars.
    return hashlib.sha256(password.encode()).hexdigest().encode()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_prehash(password), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(_prehash(plain), hashed.encode())


def generate_token() -> str:
    return secrets.token_urlsafe(32)
