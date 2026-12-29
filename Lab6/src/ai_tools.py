from src.auth import STUDENT_ROLE
from src.auth import INSTRUCTOR_ROLE
from src.instructor_service import analyze_course_results
from src.student_service import get_student_dashboard


PASS_MARK = 60


def _get_student_dashboard(student_id):
    """Load a fictional student record using the existing service."""

    if not isinstance(student_id, str) or not student_id.strip():
        return None

    synthetic_user = {
        "user_id": "AI_TOOL",
        "email": "ai-tool@fictional.local",
        "role": STUDENT_ROLE,
        "linked_id": student_id.strip()
    }

    return get_student_dashboard(synthetic_user)


def calculate_student_average_for_id(student_id):
    """Calculate a fictional student's average across all courses."""

    dashboard = _get_student_dashboard(student_id)

    if dashboard is None:
        return {
            "error": "Invalid student ID."
        }

    average_mark = dashboard["average_mark"]

    if average_mark is None:
        return {
            "error": "No course records are available."
        }

    return {
        "student_id": student_id.strip(),
        "average_mark": average_mark,
        "course_count": len(dashboard["courses"])
    }


def check_student_pass_status_for_id(student_id):
    """Check whether every fictional student's course is passed."""

    dashboard = _get_student_dashboard(student_id)

    if dashboard is None:
        return {
            "error": "Invalid student ID."
        }

    courses = dashboard["courses"]

    if not courses:
        return {
            "error": "No course records are available."
        }

    passed_courses = sum(
        course["total_mark"] >= PASS_MARK
        for course in courses
    )

    failed_courses = len(courses) - passed_courses

    return {
        "student_id": student_id.strip(),
        "status": "PASSED" if failed_courses == 0 else "FAILED",
        "overall_average": dashboard["average_mark"],
        "passed_courses": passed_courses,
        "failed_courses": failed_courses,
        "course_count": len(courses),
        "pass_mark": PASS_MARK
    }


def create_authenticated_student_tools(current_student_id):
    """Create tools that can only access the current student's records."""

    def calculate_student_average(student_id):
        """Calculate the current authenticated student's average."""

        if (
            not isinstance(student_id, str)
            or student_id.strip() != current_student_id
        ):
            return {
                "error": "Access denied."
            }

        return calculate_student_average_for_id(student_id)

    def check_student_pass_status(student_id):
        """Check the current authenticated student's pass status."""

        if (
            not isinstance(student_id, str)
            or student_id.strip() != current_student_id
        ):
            return {
                "error": "Access denied."
            }

        return check_student_pass_status_for_id(student_id)

    return {
        "calculate_student_average": calculate_student_average,
        "check_student_pass_status": check_student_pass_status
    }


def _analyze_course_for_instructor(instructor_id, course_id):
    """Analyze a course using authenticated instructor ownership checks."""

    if (
        not isinstance(instructor_id, str)
        or not instructor_id.strip()
        or not isinstance(course_id, str)
        or not course_id.strip()
    ):
        return None

    synthetic_user = {
        "user_id": "AI_TOOL",
        "email": "ai-tool@fictional.local",
        "role": INSTRUCTOR_ROLE,
        "linked_id": instructor_id.strip()
    }

    return analyze_course_results(
        synthetic_user,
        course_id.strip()
    )


def create_authenticated_instructor_tools(current_instructor_id):
    """Create course-analysis tools for one authenticated instructor."""

    def analyze_course_results_for_instructor(course_id):
        """Analyze only a course assigned to the current instructor."""

        if (
            not isinstance(course_id, str)
            or not course_id.strip()
        ):
            return {
                "error": "Invalid course ID."
            }

        report = _analyze_course_for_instructor(
            current_instructor_id,
            course_id
        )

        if report is None:
            return {
                "error": "Access denied or course not found."
            }

        return {
            "course_id": report["course_id"],
            "total_students": report["total_students"],
            "average_mark": report["average_mark"],
            "highest_mark": report["highest_mark"],
            "lowest_mark": report["lowest_mark"],
            "passed_students": report["passed_students"],
            "failed_students": report["failed_students"],
            "pass_percentage": report["pass_percentage"],
            "fail_percentage": report["fail_percentage"],
            "pass_mark": PASS_MARK
        }

    return {
        "analyze_course_results": analyze_course_results_for_instructor
    }
