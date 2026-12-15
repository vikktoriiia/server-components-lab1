from argon2 import PasswordHasher
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)

password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
)


def hash_password(password: str) -> str:
    """Generate an Argon2id password hash."""
    return password_hasher.hash(password)


def verify_password(password: str, hashed: str | None) -> bool:
    """Verify a password against its stored hash."""
    if not hashed:
        return False

    try:
        return password_hasher.verify(hashed, password)
    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError,
    ):
        return False


def password_needs_rehash(hashed: str) -> bool:
    """Check whether password hashing parameters need updating."""
    return password_hasher.check_needs_rehash(hashed)