
import streamlit as st
import pandas as pd

from src.instructor_service import (
    get_instructor_courses,
    get_course_students,
)


def show_instructor_dashboard(user):

    st.title("Instructor Dashboard")

    st.write(
        "Manage your courses and monitor your students' "
        "academic performance."
    )

    st.divider()

    # --------------------------------------
    # Retrieve instructor courses
    # --------------------------------------

    try:
        courses = get_instructor_courses(user)

    except PermissionError:
        st.error("You are not authorized to access this dashboard.")
        return

    except Exception as error:
        st.error(f"Unable to load your courses: {error}")
        return

    if not courses:
        st.warning("No courses are currently assigned to you.")
        return

    # --------------------------------------
    # Course selection
    # --------------------------------------

    st.subheader("My Courses")

    selected_course_id = st.selectbox(
        "Select a course",
        options=[course["course_id"] for course in courses],
        format_func=lambda course_id: next(
            (
                f"{course['course_name']} ({course_id})"
                for course in courses
                if course["course_id"] == course_id
            ),
            course_id,
        ),
    )

    selected_course = next(
        course
        for course in courses
        if course["course_id"] == selected_course_id
    )

    st.divider()

    # --------------------------------------
    # Course information
    # --------------------------------------

    st.subheader("Course Information")

    st.markdown(f"### {selected_course['course_name']}")

    info_col1, info_col2, info_col3 = st.columns(3)

    with info_col1:
        st.write("**Course ID**")
        st.write(selected_course["course_id"])

    with info_col2:
        st.write("**Academic Level**")
        st.write(selected_course["academic_level"])

    with info_col3:
        st.write("**Credit Hours**")
        st.write(selected_course["credit_hours"])

    st.divider()

    # --------------------------------------
    # Retrieve enrolled students
    # --------------------------------------

    try:
        students = get_course_students(
            user,
            selected_course_id,
        )

    except PermissionError:
        st.error("You are not authorized to view these students.")
        return

    except Exception as error:
        st.error(f"Unable to load course students: {error}")
        return

    if students is None:
        st.error("Unable to retrieve students for this course.")
        return

    if not students:
        st.info("No students are enrolled in this course.")
        return

    students_df = pd.DataFrame(students)

    # --------------------------------------
    # Course performance summary
    # --------------------------------------

    st.subheader("Course Performance")

    total_students = len(students_df)

    average_mark = students_df["total_mark"].mean()
    highest_mark = students_df["total_mark"].max()
    lowest_mark = students_df["total_mark"].min()

    passed_students = int(
        (students_df["total_mark"] >= 60).sum()
    )

    failed_students = total_students - passed_students

    pass_rate = (
        passed_students / total_students * 100
    )

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric("Total Students", total_students)

    with metric2:
        st.metric("Average Mark", f"{average_mark:.2f}%")

    with metric3:
        st.metric("Pass Rate", f"{pass_rate:.1f}%")

    metric4, metric5, metric6 = st.columns(3)

    with metric4:
        st.metric("Highest Mark", f"{highest_mark:.2f}")

    with metric5:
        st.metric("Lowest Mark", f"{lowest_mark:.2f}")

    with metric6:
        st.metric("Failed Students", failed_students)

    st.divider()

    # --------------------------------------
    # Grade distribution
    # --------------------------------------

    st.subheader("Grade Distribution")

    grade_counts = (
        students_df["letter_grade"]
        .value_counts()
        .reindex(["A", "B", "C", "D", "F"], fill_value=0)
    )

    grade_chart = pd.DataFrame({
        "Number of Students": grade_counts
    })

    st.bar_chart(grade_chart)

    st.divider()

    # --------------------------------------
    # Student results table
    # --------------------------------------

    st.subheader("Student Results")

    display_df = students_df.rename(
        columns={
            "student_id": "Student ID",
            "full_name": "Student Name",
            "academic_level": "Academic Level",
            "coursework_mark": "Coursework",
            "midterm_mark": "Midterm",
            "final_exam_mark": "Final Exam",
            "total_mark": "Total Mark",
            "letter_grade": "Grade",
        }
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Passing mark: 60%. "
        "Results are displayed only for courses assigned "
        "to the authenticated instructor."
    )
