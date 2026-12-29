
import pandas as pd
from pathlib import Path

from src.auth import get_linked_id, INSTRUCTOR_ROLE


# Project data directory
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def get_letter_grade(total_mark):
    """Convert a total mark into a letter grade."""

    if total_mark >= 90:
        return "A"
    elif total_mark >= 80:
        return "B"
    elif total_mark >= 70:
        return "C"
    elif total_mark >= 60:
        return "D"
    else:
        return "F"


def get_instructor_courses(user):
    """
    Return courses assigned to the authenticated instructor.
    """

    instructor_id = get_linked_id(user, INSTRUCTOR_ROLE)

    instructors = pd.read_csv(DATA_DIR / "instructors.csv")
    courses = pd.read_csv(DATA_DIR / "courses.csv")
    assignments = pd.read_csv(DATA_DIR / "instructor_courses.csv")

    # Check that the instructor exists
    instructor = instructors[
        instructors["instructor_id"] == instructor_id
    ]

    if instructor.empty:
        return []

    # Get the instructor's assigned courses
    instructor_assignments = assignments[
        assignments["instructor_id"] == instructor_id
    ]

    # Retrieve course details
    instructor_courses = instructor_assignments.merge(
        courses,
        on="course_id",
        how="inner",
        validate="many_to_one"
    )

    return instructor_courses[
        [
            "course_id",
            "course_name",
            "academic_level",
            "credit_hours",
            "academic_year",
            "semester"
        ]
    ].to_dict(orient="records")


def get_course_students(user, course_id):
    """
    Return students and grades in a course only if the
    authenticated instructor is assigned to that course.
    """

    instructor_id = get_linked_id(user, INSTRUCTOR_ROLE)

    instructors = pd.read_csv(DATA_DIR / "instructors.csv")
    courses = pd.read_csv(DATA_DIR / "courses.csv")
    assignments = pd.read_csv(DATA_DIR / "instructor_courses.csv")
    enrollments = pd.read_csv(DATA_DIR / "enrollments.csv")
    students = pd.read_csv(DATA_DIR / "students.csv")
    grades = pd.read_csv(DATA_DIR / "grades.csv")

    # Verify that the instructor exists
    instructor = instructors[
        instructors["instructor_id"] == instructor_id
    ]

    if instructor.empty:
        return None

    # Verify that the course is assigned to this instructor
    assigned_course = assignments[
        (assignments["instructor_id"] == instructor_id)
        & (assignments["course_id"] == course_id)
    ]

    if assigned_course.empty:
        return None

    # Verify that the course exists
    course = courses[
        courses["course_id"] == course_id
    ]

    if course.empty:
        return None

    # Get students enrolled in the course
    course_enrollments = enrollments[
        enrollments["course_id"] == course_id
    ]

    # Connect enrollment records with student information
    course_students = course_enrollments.merge(
        students,
        on="student_id",
        how="inner",
        validate="many_to_one"
    )

    # Retrieve grades for these students
    course_students = course_students.merge(
        grades,
        on=["student_id", "course_id"],
        how="left",
        validate="one_to_one"
    )

    # Calculate total marks and letter grades
    course_students["total_mark"] = (
        course_students["coursework_mark"]
        + course_students["midterm_mark"]
        + course_students["final_exam_mark"]
    )

    course_students["letter_grade"] = (
        course_students["total_mark"].apply(get_letter_grade)
    )

    return course_students[
        [
            "student_id",
            "full_name",
            "academic_level",
            "coursework_mark",
            "midterm_mark",
            "final_exam_mark",
            "total_mark",
            "letter_grade"
        ]
    ].to_dict(orient="records")


def analyze_course_results(user, course_id):
    """
    Analyze students' performance in a course assigned
    to the authenticated instructor.
    """

    students = get_course_students(user, course_id)

    if students is None:
        return None

    if not students:
        return {
            "course_id": course_id,
            "total_students": 0,
            "average_mark": None,
            "highest_mark": None,
            "lowest_mark": None,
            "passed_students": 0,
            "failed_students": 0,
            "pass_percentage": None,
            "fail_percentage": None,
            "low_performing_students": []
        }

    results = pd.DataFrame(students)

    total_students = len(results)

    passed = results[results["total_mark"] >= 60]
    failed = results[results["total_mark"] < 60]

    low_performing = failed[
        ["student_id", "full_name", "total_mark"]
    ].to_dict(orient="records")

    return {
        "course_id": course_id,
        "total_students": total_students,
        "average_mark": round(
            float(results["total_mark"].mean()), 2
        ),
        "highest_mark": float(results["total_mark"].max()),
        "lowest_mark": float(results["total_mark"].min()),
        "passed_students": len(passed),
        "failed_students": len(failed),
        "pass_percentage": round(
            len(passed) / total_students * 100, 2
        ),
        "fail_percentage": round(
            len(failed) / total_students * 100, 2
        ),
        "low_performing_students": low_performing
    }
