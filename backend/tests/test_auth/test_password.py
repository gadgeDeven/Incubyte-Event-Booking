from app.auth.password import hash_password, verify_password


def test_password_is_hashed_and_can_be_verified():
    password = "SecurePass123"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert verify_password(password, hashed_password)


def test_wrong_password_fails_verification():
    hashed_password = hash_password("SecurePass123")

    assert not verify_password("WrongPassword123", hashed_password)