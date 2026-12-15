from auth import (
    hash_password,
    password_needs_rehash,
    verify_password,
)


def test_password_hash_uses_argon2id():
    password = "TestPassword123!"
    hashed = hash_password(password)

    assert hashed.startswith("$argon2id$")
    assert hashed != password


def test_correct_password_verification():
    password = "TestPassword123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_incorrect_password_verification():
    hashed = hash_password("TestPassword123!")

    assert verify_password("WrongPassword", hashed) is False


def test_password_hashes_use_random_salt():
    password = "TestPassword123!"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash
    assert verify_password(password, first_hash)
    assert verify_password(password, second_hash)


def test_missing_password_hash():
    assert verify_password("TestPassword123!", None) is False


def test_empty_password_hash():
    assert verify_password("TestPassword123!", "") is False


def test_invalid_password_hash():
    assert verify_password(
        "TestPassword123!",
        "invalid_hash",
    ) is False


def test_password_does_not_need_rehash():
    hashed = hash_password("TestPassword123!")

    assert password_needs_rehash(hashed) is False
