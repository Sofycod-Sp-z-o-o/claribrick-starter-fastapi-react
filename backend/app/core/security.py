"""Password hashing (Argon2id) and session tokens."""

import hashlib
import secrets

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

# argon2-cffi's PasswordHasher is Argon2id by default.
_hasher = PasswordHasher()
# Verified when the e-mail is unknown, so the answer takes as long as for a wrong password.
_DUMMY_HASH = _hasher.hash(secrets.token_urlsafe(16))


def hash_password(plain: str) -> str:
    return _hasher.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return _hasher.verify(hashed, plain)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def burn_verification_time(plain: str) -> None:
    verify_password(plain, _DUMMY_HASH)


def needs_rehash(hashed: str) -> bool:
    return _hasher.check_needs_rehash(hashed)


def new_session_token() -> str:
    return secrets.token_urlsafe(32)


def session_id_of(token: str) -> str:
    """The value stored in sessions.id for a cookie value."""
    return hashlib.sha256(token.encode()).hexdigest()
