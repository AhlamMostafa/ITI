
import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.auth import authenticate_user


def test_valid_student_login():
    user = authenticate_user(
        "student1@university.edu",
        "Student@123",
        "student"
    )

    assert user is not None
    assert user["user_id"] == "USR001"
    assert user["role"] == "student"
    assert user["linked_id"] == "STU001"


def test_invalid_password():
    user = authenticate_user(
        "student1@university.edu",
        "WrongPassword",
        "student"
    )

    assert user is None


def test_wrong_role():
    user = authenticate_user(
        "student1@university.edu",
        "Student@123",
        "instructor"
    )

    assert user is None


def test_unknown_email():
    user = authenticate_user(
        "unknown@university.edu",
        "Student@123",
        "student"
    )

    assert user is None

from src.auth import require_role


def test_admin_access():
    user = authenticate_user(
        "admin1@university.edu",
        "Admin@123",
        "admin"
    )

    assert require_role(user, ["admin"]) is True


def test_student_cannot_access_admin_features():
    user = authenticate_user(
        "student1@university.edu",
        "Student@123",
        "student"
    )

    assert require_role(user, ["admin"]) is False


def test_instructor_access():
    user = authenticate_user(
        "instructor1@university.edu",
        "Teacher@123",
        "instructor"
    )

    assert require_role(user, ["instructor"]) is True


def test_unauthenticated_user_access():
    assert require_role(None, ["admin"]) is False
