
import os

from itsdangerous import (
    URLSafeTimedSerializer,
    BadSignature,
    SignatureExpired,
)

from src.auth import get_user_by_id


SESSION_MAX_AGE = 7 * 24 * 60 * 60

COOKIE_NAME = "dreams_university_session"

COOKIE_SECURE = (
    os.getenv("COOKIE_SECURE", "false").strip().lower()
    == "true"
)


def _get_serializer():
    """Create a serializer using the secret configured in .env."""

    secret_key = os.getenv("AUTH_SECRET_KEY")

    if not secret_key:
        raise RuntimeError(
            "AUTH_SECRET_KEY is missing from the environment."
        )

    return URLSafeTimedSerializer(
        secret_key=secret_key,
        salt="dreams-university-auth-v1",
    )


def create_session_token(user_id):
    """Create a signed token containing the user's ID."""

    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("A valid user ID is required.")

    serializer = _get_serializer()

    return serializer.dumps({
        "user_id": user_id.strip()
    })


def load_user_from_token(token):
    """
    Validate a signed token and retrieve its current account.
    Return None if the token is invalid or expired.
    """

    if not isinstance(token, str) or not token:
        return None

    try:
        serializer = _get_serializer()

        data = serializer.loads(
            token,
            max_age=SESSION_MAX_AGE,
        )

        if not isinstance(data, dict):
            return None

        user_id = data.get("user_id")

        if not isinstance(user_id, str):
            return None

        return get_user_by_id(user_id)

    except (
        BadSignature,
        SignatureExpired,
        RuntimeError,
        ValueError,
        TypeError,
    ):
        return None
