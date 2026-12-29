
from pathlib import Path
import pandas as pd

# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"

# Load CSV files
files = {
    "students": "students.csv",
    "courses": "courses.csv",
    "instructors": "instructors.csv",
    "admins": "admins.csv",
    "enrollments": "enrollments.csv",
    "instructor_courses": "instructor_courses.csv",
    "grades": "grades.csv",
    "users": "users.csv",
}

data = {
    name: pd.read_csv(DATA_DIR / filename, dtype=str)
    for name, filename in files.items()
}

errors = []


def check(condition, message):
    if condition:
        print(f"[PASS] {message}")
    else:
        print(f"[FAIL] {message}")
        errors.append(message)


# 1. Check record counts
expected_counts = {
    "students": 16,
    "courses": 16,
    "instructors": 4,
    "admins": 2,
    "enrollments": 64,
    "instructor_courses": 16,
    "grades": 64,
    "users": 8,
}

print("\n=== Record Counts ===")

for name, expected in expected_counts.items():
    check(
        len(data[name]) == expected,
        f"{name}: expected {expected}, found {len(data[name])}"
    )


# 2. Check duplicate IDs
id_columns = {
    "students": "student_id",
    "courses": "course_id",
    "instructors": "instructor_id",
    "admins": "admin_id",
    "enrollments": "enrollment_id",
    "instructor_courses": "assignment_id",
    "grades": "grade_id",
    "users": "user_id",
}

print("\n=== Duplicate IDs ===")

for name, column in id_columns.items():
    check(
        not data[name][column].duplicated().any(),
        f"No duplicate IDs in {name}"
    )


# 3. Check student and course relationships
students = data["students"].set_index("student_id")
courses = data["courses"].set_index("course_id")
enrollments = data["enrollments"]
grades = data["grades"]

print("\n=== Enrollment Relationships ===")

check(
    enrollments["student_id"].isin(students.index).all(),
    "All enrollments reference existing students"
)

check(
    enrollments["course_id"].isin(courses.index).all(),
    "All enrollments reference existing courses"
)

student_levels = enrollments["student_id"].map(students["academic_level"])
course_levels = enrollments["course_id"].map(courses["academic_level"])

check(
    (student_levels == course_levels).all(),
    "Students are enrolled only in courses from their academic level"
)

check(
    (enrollments.groupby("student_id").size() == 4).all(),
    "Every student is enrolled in exactly 4 courses"
)

check(
    (enrollments.groupby("course_id").size() == 4).all(),
    "Every course has exactly 4 enrolled students"
)

check(
    not enrollments.duplicated(["student_id", "course_id"]).any(),
    "No duplicate student-course enrollments"
)


# 4. Check grades
print("\n=== Grades ===")

check(
    grades["student_id"].isin(students.index).all(),
    "All grades reference existing students"
)

check(
    grades["course_id"].isin(courses.index).all(),
    "All grades reference existing courses"
)

check(
    not grades.duplicated(["student_id", "course_id"]).any(),
    "No duplicate grades for the same student and course"
)

enrollment_pairs = set(
    zip(enrollments["student_id"], enrollments["course_id"])
)

grade_pairs = set(
    zip(grades["student_id"], grades["course_id"])
)

check(
    grade_pairs == enrollment_pairs,
    "Every enrollment has exactly one grade record"
)

for column, maximum in {
    "coursework_mark": 20,
    "midterm_mark": 20,
    "final_exam_mark": 60,
}.items():
    marks = pd.to_numeric(grades[column], errors="coerce")

    check(
        marks.notna().all() and marks.between(0, maximum).all(),
        f"{column} values are between 0 and {maximum}"
    )


# 5. Check instructor assignments
print("\n=== Instructor Assignments ===")

assignments = data["instructor_courses"]

check(
    assignments["instructor_id"].isin(
        data["instructors"]["instructor_id"]
    ).all(),
    "All assignments reference existing instructors"
)

check(
    assignments["course_id"].isin(courses.index).all(),
    "All assignments reference existing courses"
)

check(
    not assignments["course_id"].duplicated().any(),
    "Every course has only one assigned instructor"
)


# 6. Check user accounts
print("\n=== User Accounts ===")

users = data["users"]

valid_profiles = {
    "student": set(data["students"]["student_id"]),
    "instructor": set(data["instructors"]["instructor_id"]),
    "admin": set(data["admins"]["admin_id"]),
}

profile_check = all(
    row.linked_id in valid_profiles.get(row.role, set())
    for row in users.itertuples()
)

check(
    profile_check,
    "Every user account references an existing profile"
)

check(
    not users["email"].duplicated().any(),
    "No duplicate email addresses"
)


# Final result
print("\n=== Final Result ===")

if errors:
    print(f"Validation failed: {len(errors)} issue(s) found.")
else:
    print("All data validation checks passed!")
