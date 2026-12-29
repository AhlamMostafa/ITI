
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.auth import authenticate_user

from src.student_service import get_student_dashboard

from src.instructor_service import (
    get_instructor_courses,
    get_course_students,
    analyze_course_results,
)

from src.admin_service import (
    get_all_students,
    get_all_instructors,
    get_all_courses,
    get_admin_overview,
    get_all_documents,
    add_document,
    update_document,
    delete_document,
)


def login(email, password, role):
    user = authenticate_user(email, password, role)

    assert user is not None, f"Login failed for {email}"

    return user


# -------------------------
# Student security tests
# -------------------------

def test_student_can_access_own_dashboard():
    user = login(
        "student1@university.edu",
        "Student@123",
        "student",
    )

    dashboard = get_student_dashboard(user)

    assert dashboard is not None
    assert dashboard["student"]["student_id"] == user["linked_id"]


def test_student_cannot_choose_another_student_id():
    user = login(
        "student1@university.edu",
        "Student@123",
        "student",
    )

    with pytest.raises(TypeError):
        get_student_dashboard(user, "STU002")


def test_instructor_cannot_access_student_dashboard():
    user = login(
        "instructor1@university.edu",
        "Teacher@123",
        "instructor",
    )

    with pytest.raises(PermissionError):
        get_student_dashboard(user)


def test_unauthenticated_user_cannot_access_student_dashboard():
    with pytest.raises(PermissionError):
        get_student_dashboard(None)


# -------------------------
# Instructor security tests
# -------------------------

def test_instructor_can_access_own_courses():
    user = login(
        "instructor1@university.edu",
        "Teacher@123",
        "instructor",
    )

    courses = get_instructor_courses(user)

    assert isinstance(courses, list)
    assert len(courses) > 0


def test_instructor_cannot_access_unassigned_course():
    user = login(
        "instructor1@university.edu",
        "Teacher@123",
        "instructor",
    )

    assert get_course_students(user, "CS102") is None
    assert analyze_course_results(user, "CS102") is None


def test_student_cannot_access_instructor_courses():
    user = login(
        "student1@university.edu",
        "Student@123",
        "student",
    )

    with pytest.raises(PermissionError):
        get_instructor_courses(user)


def test_student_cannot_access_course_students():
    user = login(
        "student1@university.edu",
        "Student@123",
        "student",
    )

    with pytest.raises(PermissionError):
        get_course_students(user, "CS101")


def test_student_cannot_analyze_course_results():
    user = login(
        "student1@university.edu",
        "Student@123",
        "student",
    )

    with pytest.raises(PermissionError):
        analyze_course_results(user, "CS101")


def test_unauthenticated_user_cannot_access_instructor_courses():
    with pytest.raises(PermissionError):
        get_instructor_courses(None)


# -------------------------
# Admin security tests
# -------------------------

ADMIN_READ_OPERATIONS = [
    get_all_students,
    get_all_instructors,
    get_all_courses,
    get_admin_overview,
    get_all_documents,
]


@pytest.mark.parametrize(
    "admin_operation",
    ADMIN_READ_OPERATIONS,
)
def test_student_cannot_access_admin_read_operations(admin_operation):
    user = login(
        "student1@university.edu",
        "Student@123",
        "student",
    )

    with pytest.raises(PermissionError):
        admin_operation(user)


@pytest.mark.parametrize(
    "admin_operation",
    ADMIN_READ_OPERATIONS,
)
def test_instructor_cannot_access_admin_read_operations(admin_operation):
    user = login(
        "instructor1@university.edu",
        "Teacher@123",
        "instructor",
    )

    with pytest.raises(PermissionError):
        admin_operation(user)


def test_unauthenticated_user_cannot_access_admin():
    with pytest.raises(PermissionError):
        get_admin_overview(None)


def test_admin_can_access_admin_overview():
    user = login(
        "admin1@university.edu",
        "Admin@123",
        "admin",
    )

    overview = get_admin_overview(user)

    assert overview is not None
    assert "total_students" in overview


def test_admin_can_view_documents():
    user = login(
        "admin1@university.edu",
        "Admin@123",
        "admin",
    )

    documents = get_all_documents(user)

    assert isinstance(documents, list)


# -------------------------
# Admin document write security
# -------------------------

def test_student_cannot_add_document():
    user = login(
        "student1@university.edu",
        "Student@123",
        "student",
    )

    with pytest.raises(PermissionError):
        add_document(user, "test.txt", b"Test content")


def test_instructor_cannot_update_document():
    user = login(
        "instructor1@university.edu",
        "Teacher@123",
        "instructor",
    )

    with pytest.raises(PermissionError):
        update_document(user, "test.txt", b"Updated content")


def test_student_cannot_delete_document():
    user = login(
        "student1@university.edu",
        "Student@123",
        "student",
    )

    with pytest.raises(PermissionError):
        delete_document(user, "test.txt")


def test_unauthenticated_user_cannot_add_document():
    with pytest.raises(PermissionError):
        add_document(None, "test.txt", b"Test content")


def test_unauthenticated_user_cannot_update_document():
    with pytest.raises(PermissionError):
        update_document(None, "test.txt", b"Updated content")


def test_unauthenticated_user_cannot_delete_document():
    with pytest.raises(PermissionError):
        delete_document(None, "test.txt")
