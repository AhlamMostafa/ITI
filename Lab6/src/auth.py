
import csv
import base64
import hashlib
import hmac

from pathlib import Path


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "users.csv"
)

HASH_NAME = "sha256"
ITERATIONS = 200_000

STUDENT_ROLE = "student"
INSTRUCTOR_ROLE = "instructor"
ADMIN_ROLE = "admin"


def _safe_user_data(user):
    """Return only the account fields needed by the application."""
    return {
        "user_id": user["user_id"],
        "email": user["email"],
        "role": user["role"].strip().lower(),
        "linked_id": user["linked_id"],
    }


def verify_password(password, salt, stored_hash):
    """Verify a password against its stored PBKDF2 hash."""

    if not all(isinstance(value, str) for value in (
        password, salt, stored_hash
    )):
        return False

    try:
        salt_bytes = base64.b64decode(salt, validate=True)

        calculated_hash = hashlib.pbkdf2_hmac(
            HASH_NAME,
            password.encode("utf-8"),
            salt_bytes,
            ITERATIONS
        )

        calculated_hash_b64 = base64.b64encode(
            calculated_hash
        ).decode("utf-8")

        return hmac.compare_digest(
            calculated_hash_b64,
            stored_hash
        )

    except (ValueError, TypeError):
        return False


def authenticate_user(email, password, selected_role):
    """
    Authenticate using email, password, and selected role.
    Return safe account data or None.
    """

    if not all(isinstance(value, str) for value in (
        email, password, selected_role
    )):
        return None

    email = email.strip().lower()
    selected_role = selected_role.strip().lower()

    if not email or not password or not selected_role:
        return None

    try:
        with open(
            DATA_FILE,
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            users = csv.DictReader(file)

            for user in users:

                if not all(user.get(field) for field in (
                    "email",
                    "role",
                    "password_salt",
                    "password_hash",
                    "user_id",
                    "linked_id"
                )):
                    continue

                email_matches = (
                    user["email"].strip().lower() == email
                )

                role_matches = (
                    user["role"].strip().lower() == selected_role
                )

                if email_matches and role_matches:

                    if not verify_password(
                        password,
                        user["password_salt"],
                        user["password_hash"]
                    ):
                        return None

                    return _safe_user_data(user)

    except (OSError, csv.Error):
        return None

    return None


def get_user_by_id(user_id):
    """
    Retrieve an existing account using its unique user ID.
    Used only after validating a signed session token.
    """

    if not isinstance(user_id, str) or not user_id.strip():
        return None

    try:
        with open(
            DATA_FILE,
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            users = csv.DictReader(file)

            for user in users:

                if not all(user.get(field) for field in (
                    "user_id",
                    "email",
                    "role",
                    "linked_id"
                )):
                    continue

                if user["user_id"].strip() == user_id.strip():
                    return _safe_user_data(user)

    except (OSError, csv.Error):
        return None

    return None


def require_role(user, allowed_roles):
    """Check whether an authenticated user has an allowed role."""

    if not isinstance(user, dict):
        return False

    user_role = user.get("role")

    if not isinstance(user_role, str):
        return False

    if not isinstance(allowed_roles, (list, tuple, set)):
        return False

    return user_role.strip().lower() in {
        role.strip().lower()
        for role in allowed_roles
        if isinstance(role, str)
    }


def require_authenticated_role(user, allowed_roles):
    """Raise PermissionError if the user lacks an allowed role."""

    if not require_role(user, allowed_roles):
        raise PermissionError(
            "You are not authorized to perform this operation."
        )

    return True


def get_linked_id(user, required_role):
    """Return the ID linked to the authenticated student or instructor."""

    if required_role not in (
        STUDENT_ROLE,
        INSTRUCTOR_ROLE
    ):
        raise ValueError(
            "Linked IDs are only available for students and instructors."
        )

    require_authenticated_role(user, [required_role])

    linked_id = user.get("linked_id")

    if not isinstance(linked_id, str) or not linked_id.strip():
        raise PermissionError(
            "No valid account link is configured for this user."
        )

    return linked_id.strip()
