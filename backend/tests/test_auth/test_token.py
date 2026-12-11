
from app.auth.token import create_access_token, verify_access_token


def test_create_token_returns_valid_user_token():
    token = create_access_token(user_id=1)

    payload = verify_access_token(token)

    assert payload["sub"] == "1"
    assert "exp" in payload


def test_tampered_token_is_rejected():
    token = create_access_token(user_id=1)

    tampered_token = token + "tampered"

    assert verify_access_token(tampered_token) is None



def test_expired_token_is_rejected():
    token = create_access_token(user_id=1, expires_in=-1)

    assert verify_access_token(token) is None
