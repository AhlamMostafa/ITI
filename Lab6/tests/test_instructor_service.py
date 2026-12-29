
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pytest

from src.auth import authenticate_user
from src.instructor_service import (
    get_instructor_courses,
    get_course_students,
    analyze_course_results
)


@pytest.fixture
def instructor_one():
    return authenticate_user(
        "instructor1@university.edu",
        "Teacher@123",
        "instructor"
    )


def test_instructor_courses(instructor_one):
    courses = get_instructor_courses(instructor_one)

    assert len(courses) == 4

    course_ids = {
        course["course_id"] for course in courses
    }

    assert course_ids == {"CS101", "CS201", "CS301", "CS401"}


def test_unknown_linked_instructor_returns_empty_list():
    user = {
        "user_id": "USR999",
        "email": "unknown@university.edu",
        "role": "instructor",
        "linked_id": "INS999"
    }

    courses = get_instructor_courses(user)

    assert courses == []


def test_instructor_can_view_assigned_course_students(instructor_one):
    students = get_course_students(instructor_one, "CS101")

    assert students is not None
    assert len(students) == 4

    for student in students:
        assert student["coursework_mark"] is not None
        assert student["midterm_mark"] is not None
        assert student["final_exam_mark"] is not None
        assert student["total_mark"] is not None


def test_instructor_cannot_view_unassigned_course(instructor_one):
    students = get_course_students(instructor_one, "CS102")

    assert students is None


def test_unknown_course_returns_none(instructor_one):
    students = get_course_students(instructor_one, "CS999")

    assert students is None


def test_course_analytics_returns_correct_structure(instructor_one):
    report = analyze_course_results(instructor_one, "CS101")

    assert report is not None
    assert report["course_id"] == "CS101"
    assert report["total_students"] == 4

    assert "average_mark" in report
    assert "highest_mark" in report
    assert "lowest_mark" in report
    assert "passed_students" in report
    assert "failed_students" in report


def test_course_analytics_calculations(instructor_one):
    report = analyze_course_results(instructor_one, "CS101")

    students = get_course_students(instructor_one, "CS101")

    marks = [student["total_mark"] for student in students]

    expected_average = round(sum(marks) / len(marks), 2)

    assert report["average_mark"] == expected_average
    assert report["highest_mark"] == max(marks)
    assert report["lowest_mark"] == min(marks)


def test_pass_and_fail_counts_are_consistent(instructor_one):
    report = analyze_course_results(instructor_one, "CS101")

    assert (
        report["passed_students"] + report["failed_students"]
        == report["total_students"]
    )

    assert (
        report["pass_percentage"] + report["fail_percentage"]
        == 100
    )


def test_low_performing_students_are_failing_students(instructor_one):
    report = analyze_course_results(instructor_one, "CS101")

    for student in report["low_performing_students"]:
        assert student["total_mark"] < 60


def test_instructor_cannot_analyze_unassigned_course(instructor_one):
    report = analyze_course_results(instructor_one, "CS102")

    assert report is None


def test_unauthenticated_user_cannot_access_instructor_courses():
    with pytest.raises(PermissionError):
        get_instructor_courses(None)


def test_student_cannot_access_instructor_courses():
    student = authenticate_user(
        "student1@university.edu",
        "Student@123",
        "student"
    )

    with pytest.raises(PermissionError):
        get_instructor_courses(student)


def test_student_cannot_view_course_students():
    student = authenticate_user(
        "student1@university.edu",
        "Student@123",
        "student"
    )

    with pytest.raises(PermissionError):
        get_course_students(student, "CS101")


def test_student_cannot_analyze_course_results():
    student = authenticate_user(
        "student1@university.edu",
        "Student@123",
        "student"
    )

    with pytest.raises(PermissionError):
        analyze_course_results(student, "CS101")
