
import pandas as pd
from pathlib import Path

from src.auth import get_linked_id, STUDENT_ROLE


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


def get_student_dashboard(user):
    """
    Retrieve the authenticated student's academic profile,
    enrolled courses, and grades.

    The student ID is always derived from the authenticated
    user's linked_id. It cannot be supplied by the student.
    """

    # Verify the user's role and retrieve their linked student ID
    student_id = get_linked_id(user, STUDENT_ROLE)

    # Load the required CSV files
    students = pd.read_csv(DATA_DIR / "students.csv")
    courses = pd.read_csv(DATA_DIR / "courses.csv")
    enrollments = pd.read_csv(DATA_DIR / "enrollments.csv")
    grades = pd.read_csv(DATA_DIR / "grades.csv")

    # Find the authenticated student
    student_record = students[
        students["student_id"] == student_id
    ]

    if student_record.empty:
        return None

    student_info = student_record.iloc[0].to_dict()

    # Get only this student's enrollments
    student_enrollments = enrollments[
        enrollments["student_id"] == student_id
    ]

    # Connect enrollments with course information
    student_courses = student_enrollments.merge(
        courses,
        on="course_id",
        how="left",
        validate="many_to_one"
    )

    # Connect courses with their grades
    student_courses = student_courses.merge(
        grades,
        on=["student_id", "course_id"],
        how="left",
        validate="one_to_one"
    )

    # Calculate total marks and letter grades
    student_courses["total_mark"] = (
        student_courses["coursework_mark"]
        + student_courses["midterm_mark"]
        + student_courses["final_exam_mark"]
    )

    student_courses["letter_grade"] = (
        student_courses["total_mark"].apply(get_letter_grade)
    )

    # Calculate the student's average mark
    average_mark = (
        student_courses["total_mark"].mean()
        if not student_courses.empty
        else None
    )

    # Prepare the course records
    course_records = student_courses[
        [
            "course_id",
            "course_name",
            "academic_level",
            "coursework_mark",
            "midterm_mark",
            "final_exam_mark",
            "total_mark",
            "letter_grade"
        ]
    ].to_dict(orient="records")

    return {
        "student": student_info,
        "courses": course_records,
        "average_mark": (
            round(float(average_mark), 2)
            if pd.notna(average_mark)
            else None
        )
    }
