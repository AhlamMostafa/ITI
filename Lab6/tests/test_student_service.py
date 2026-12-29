
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pytest

from src.auth import authenticate_user
from src.student_service import (
    get_student_dashboard,
    get_letter_grade
)


@pytest.fixture
def student_one():
    return authenticate_user(
        "student1@university.edu",
        "Student@123",
        "student"
    )


def test_student_dashboard_returns_correct_profile(student_one):
    dashboard = get_student_dashboard(student_one)

    assert dashboard is not None
    assert dashboard["student"]["student_id"] == "STU001"
    assert dashboard["student"]["full_name"] == "Ahmed Mohamed"


def test_student_has_four_courses(student_one):
    dashboard = get_student_dashboard(student_one)

    assert len(dashboard["courses"]) == 4


def test_course_grades_and_totals(student_one):
    dashboard = get_student_dashboard(student_one)

    for course in dashboard["courses"]:
        expected_total = (
            course["coursework_mark"]
            + course["midterm_mark"]
            + course["final_exam_mark"]
        )

        assert course["total_mark"] == expected_total
        assert course["letter_grade"] == get_letter_grade(
            expected_total
        )


def test_student_average_is_calculated(student_one):
    dashboard = get_student_dashboard(student_one)

    expected_average = sum(
        course["total_mark"]
        for course in dashboard["courses"]
    ) / 4

    assert dashboard["average_mark"] == round(expected_average, 2)


def test_student_cannot_access_another_students_id(student_one):
    dashboard = get_student_dashboard(student_one)

    assert dashboard["student"]["student_id"] == "STU001"
    assert dashboard["student"]["student_id"] != "STU005"


def test_unknown_linked_student_returns_none():
    user = {
        "user_id": "USR999",
        "email": "unknown@university.edu",
        "role": "student",
        "linked_id": "STU999"
    }

    dashboard = get_student_dashboard(user)

    assert dashboard is None


def test_unauthenticated_user_cannot_access_dashboard():
    with pytest.raises(PermissionError):
        get_student_dashboard(None)


def test_instructor_cannot_access_student_dashboard():
    instructor = authenticate_user(
        "instructor1@university.edu",
        "Teacher@123",
        "instructor"
    )

    with pytest.raises(PermissionError):
        get_student_dashboard(instructor)


def test_letter_grade_boundaries():
    assert get_letter_grade(95) == "A"
    assert get_letter_grade(85) == "B"
    assert get_letter_grade(75) == "C"
    assert get_letter_grade(65) == "D"
    assert get_letter_grade(55) == "F"
