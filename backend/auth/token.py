
import os
import json
import time
import hmac
import hashlib
import base64


SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "development-secret-key-change-before-production",
)


def encode_data(data):
    json_data = json.dumps(data).encode("utf-8")
    return base64.urlsafe_b64encode(json_data).decode("utf-8").rstrip("=")


def decode_data(data):
    padding = "=" * (-len(data) % 4)
    decoded = base64.urlsafe_b64decode(data + padding)
    return json.loads(decoded.decode("utf-8"))


def create_access_token(user_id, expires_in=3600):
    payload = {
        "sub": str(user_id),
        "exp": int(time.time()) + expires_in,
    }

    encoded_payload = encode_data(payload)

    signature = hmac.new(
        SECRET_KEY.encode("utf-8"),
        encoded_payload.encode("utf-8"),
        hashlib.sha256,
    ).digest()

    encoded_signature = base64.urlsafe_b64encode(
        signature
    ).decode("utf-8").rstrip("=")

    return f"{encoded_payload}.{encoded_signature}"


def verify_access_token(token):
    try:
        encoded_payload, encoded_signature = token.split(".")

        expected_signature = hmac.new(
            SECRET_KEY.encode("utf-8"),
            encoded_payload.encode("utf-8"),
            hashlib.sha256,
        ).digest()

        actual_signature = base64.urlsafe_b64decode(
            encoded_signature + "=" * (-len(encoded_signature) % 4)
        )

        if not hmac.compare_digest(
            expected_signature,
            actual_signature,
        ):
            return None

        payload = decode_data(encoded_payload)

        if payload["exp"] <= int(time.time()):
            return None

        return payload

    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        return None
