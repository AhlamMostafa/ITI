
import streamlit as st
import pandas as pd

from src.student_service import get_student_dashboard


def show_student_dashboard(user):

    st.title("Student Dashboard")

    st.write(
        "Welcome to your academic dashboard. "
        "Here you can track your academic performance."
    )

    st.divider()

    # Retrieve authenticated student's data
    try:
        dashboard = get_student_dashboard(user)

    except PermissionError:
        st.error("You are not authorized to access this dashboard.")
        return

    except Exception as error:
        st.error(f"Unable to load your dashboard: {error}")
        return

    if dashboard is None:
        st.warning("Student information could not be found.")
        return

    student = dashboard["student"]
    courses = dashboard["courses"]
    average_mark = dashboard["average_mark"]

    # --------------------------------------
    # Student information
    # --------------------------------------

    st.subheader("Student Information")

    st.markdown(f"### {student.get('full_name', 'Student')}")

    info_col1, info_col2 = st.columns(2)

    with info_col1:
        st.write("**Student ID**")
        st.write(student.get("student_id", "N/A"))

    with info_col2:
        st.write("**Academic Level**")
        st.write(student.get("academic_level", "N/A"))

    st.divider()

    # --------------------------------------
    # Academic summary
    # --------------------------------------

    st.subheader("Academic Summary")

    total_courses = len(courses)

    average_display = (
        f"{average_mark:.2f}%"
        if average_mark is not None
        else "N/A"
    )

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric(
            "Enrolled Courses",
            total_courses,
        )

    with metric2:
        st.metric(
            "Overall Average",
            average_display,
        )

    with metric3:
        passed_courses = sum(
            course["total_mark"] >= 60
            for course in courses
        )

        st.metric(
            "Passed Courses",
            passed_courses,
        )

    st.divider()

    # --------------------------------------
    # Course results
    # --------------------------------------

    st.subheader("Course Results")

    if not courses:

        st.info("No course results are currently available.")

    else:

        courses_df = pd.DataFrame(courses)

        courses_df = courses_df.rename(
            columns={
                "course_id": "Course ID",
                "course_name": "Course Name",
                "academic_level": "Academic Level",
                "coursework_mark": "Coursework",
                "midterm_mark": "Midterm",
                "final_exam_mark": "Final Exam",
                "total_mark": "Total Mark",
                "letter_grade": "Grade",
            }
        )

        st.dataframe(
            courses_df,
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            "Passing mark: 60%. "
            "Grades are calculated using the university's "
            "configured grading scale."
        )
