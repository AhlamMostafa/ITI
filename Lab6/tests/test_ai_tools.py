from src.ai_tools import (
    calculate_student_average_for_id,
    check_student_pass_status_for_id,
    create_authenticated_instructor_tools,
    create_authenticated_student_tools
)


def test_calculate_student_average_for_stu001():
    result = calculate_student_average_for_id("STU001")

    assert result == {
        "student_id": "STU001",
        "average_mark": 81.5,
        "course_count": 4
    }


def test_calculate_student_average_invalid_id():
    result = calculate_student_average_for_id("STU999")

    assert result == {
        "error": "Invalid student ID."
    }


def test_check_pass_status_for_passing_student():
    result = check_student_pass_status_for_id("STU001")

    assert result["status"] == "PASSED"
    assert result["passed_courses"] == 4
    assert result["failed_courses"] == 0
    assert result["pass_mark"] == 60


def test_check_pass_status_for_failing_student():
    result = check_student_pass_status_for_id("STU003")

    assert result["status"] == "FAILED"
    assert result["passed_courses"] == 1
    assert result["failed_courses"] == 3


def test_check_pass_status_invalid_id():
    result = check_student_pass_status_for_id("STU999")

    assert result == {
        "error": "Invalid student ID."
    }


def test_authenticated_tools_reject_another_student():
    tools = create_authenticated_student_tools("STU001")

    average = tools["calculate_student_average"]("STU005")
    status = tools["check_student_pass_status"]("STU005")

    assert average == {
        "error": "Access denied."
    }
    assert status == {
        "error": "Access denied."
    }


def test_authenticated_tools_use_current_student():
    tools = create_authenticated_student_tools("STU001")

    average = tools["calculate_student_average"]("STU001")
    status = tools["check_student_pass_status"]("STU001")

    assert average["average_mark"] == 81.5
    assert status["status"] == "PASSED"


def test_instructor_course_analysis_calculations():
    tools = create_authenticated_instructor_tools("INS001")

    result = tools["analyze_course_results"]("CS101")

    assert result["course_id"] == "CS101"
    assert result["total_students"] == 4
    assert result["average_mark"] == 77.25
    assert result["passed_students"] == 3
    assert result["failed_students"] == 1
    assert result["pass_percentage"] == 75
    assert result["fail_percentage"] == 25
    assert result["pass_mark"] == 60
    assert "low_performing_students" not in result


def test_instructor_cannot_analyze_another_instructor_course():
    tools = create_authenticated_instructor_tools("INS001")

    result = tools["analyze_course_results"]("CS102")

    assert result == {
        "error": "Access denied or course not found."
    }


def test_instructor_two_can_analyze_own_course():
    tools = create_authenticated_instructor_tools("INS002")

    result = tools["analyze_course_results"]("CS102")

    assert result["course_id"] == "CS102"
    assert result["total_students"] == 4


def test_instructor_tool_rejects_invalid_course():
    tools = create_authenticated_instructor_tools("INS001")

    result = tools["analyze_course_results"]("CS999")

    assert result == {
        "error": "Access denied or course not found."
    }
