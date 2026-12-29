
import streamlit as st
import pandas as pd
from pathlib import Path

from src.admin_service import (
    get_admin_overview,
    get_all_students,
    get_all_instructors,
    get_all_courses,
    get_all_documents,
    add_document,
    update_document,
    delete_document,
)
from src.usage_tracker import get_usage_summary


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


# ==========================================
# Overview
# ==========================================

def show_overview(user):

    st.title("Administration Overview")

    st.write(
        "Monitor the university's academic data "
        "and administrative activities."
    )

    try:
        overview = get_admin_overview(user)

    except Exception as error:
        st.error(f"Unable to load overview: {error}")
        return

    metrics = [
        ("Total Students", overview["total_students"]),
        ("Total Instructors", overview["total_instructors"]),
        ("Total Courses", overview["total_courses"]),
        ("Total Administrators", overview["total_admins"]),
        ("Total Enrollments", overview["total_enrollments"]),
    ]

    for start in range(0, len(metrics), 3):

        columns = st.columns(3)

        for column, metric in zip(
            columns,
            metrics[start:start + 3],
        ):
            with column:
                st.metric(metric[0], metric[1])


# ==========================================
# Students
# ==========================================

def show_students(user):

    st.title("Student Management")

    try:
        students = get_all_students(user)

    except Exception as error:
        st.error(f"Unable to load students: {error}")
        return

    if not students:
        st.info("No student records found.")
        return

    students_df = pd.DataFrame(students)

    st.metric("Total Students", len(students_df))

    search = st.text_input(
        "Search students",
        placeholder="Search by name or student ID",
        key="admin_student_search",
    )

    if search.strip():

        mask = students_df.astype(str).apply(
            lambda column: column.str.contains(
                search.strip(),
                case=False,
                na=False,
            )
        ).any(axis=1)

        students_df = students_df[mask]

    st.dataframe(
        students_df,
        use_container_width=True,
        hide_index=True,
    )


# ==========================================
# Instructors
# ==========================================

def show_instructors(user):

    st.title("Instructor Management")

    try:
        instructors = get_all_instructors(user)

    except Exception as error:
        st.error(f"Unable to load instructors: {error}")
        return

    if not instructors:
        st.info("No instructor records found.")
        return

    instructors_df = pd.DataFrame(instructors)

    st.metric("Total Instructors", len(instructors_df))

    search = st.text_input(
        "Search instructors",
        placeholder="Search by name or instructor ID",
        key="admin_instructor_search",
    )

    if search.strip():

        mask = instructors_df.astype(str).apply(
            lambda column: column.str.contains(
                search.strip(),
                case=False,
                na=False,
            )
        ).any(axis=1)

        instructors_df = instructors_df[mask]

    st.dataframe(
        instructors_df,
        use_container_width=True,
        hide_index=True,
    )


# ==========================================
# Courses
# ==========================================

def show_courses(user):

    st.title("Course Management")

    try:
        courses = get_all_courses(user)

    except Exception as error:
        st.error(f"Unable to load courses: {error}")
        return

    if not courses:
        st.info("No course records found.")
        return

    courses_df = pd.DataFrame(courses)

    st.metric("Total Courses", len(courses_df))

    if "academic_level" in courses_df.columns:

        levels = sorted(
            courses_df["academic_level"].dropna().unique(),
            key=str,
        )

        selected_level = st.selectbox(
            "Filter by academic level",
            ["All Levels"] + list(levels),
        )

        if selected_level != "All Levels":
            courses_df = courses_df[
                courses_df["academic_level"] == selected_level
            ]

    st.dataframe(
        courses_df,
        use_container_width=True,
        hide_index=True,
    )


# ==========================================
# Documents
# ==========================================

def show_documents(user):

    st.title("Knowledge Base Documents")

    st.write(
        "Manage the documents stored locally "
        "for the university knowledge base."
    )

    st.warning(
        "Changes made here affect local documents only. "
        "They are not automatically synchronized with "
        "the Gemini File Search Store."
    )

    # --------------------------------------
    # Current documents
    # --------------------------------------

    st.subheader("Current Documents")

    try:
        documents = get_all_documents(user)

    except Exception as error:
        st.error(f"Unable to load documents: {error}")
        return

    if documents:

        documents_df = pd.DataFrame(documents)

        st.dataframe(
            documents_df,
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.info("No documents have been uploaded yet.")

    st.divider()

    # --------------------------------------
    # Add document
    # --------------------------------------

    st.subheader("Upload a New Document")

    new_file = st.file_uploader(
        "Choose a document",
        type=["txt", "pdf", "docx"],
        key="new_document_upload",
    )

    if st.button(
        "Upload Document",
        disabled=new_file is None,
        key="upload_document_button",
    ):

        try:
            add_document(
                user,
                new_file.name,
                new_file.getvalue(),
            )

            st.success(
                f"{new_file.name} was uploaded successfully."
            )

            st.rerun()

        except Exception as error:

            st.error(f"Upload failed: {error}")

    st.divider()

    # --------------------------------------
    # Update document
    # --------------------------------------

    st.subheader("Update an Existing Document")

    if documents:

        document_names = [
            document["file_name"]
            for document in documents
        ]

        selected_document = st.selectbox(
            "Select a document to update",
            document_names,
            key="document_to_update",
        )

        updated_file = st.file_uploader(
            "Choose the replacement file",
            type=["txt", "pdf", "docx"],
            key="updated_document_upload",
        )

        if st.button(
            "Update Document",
            disabled=updated_file is None,
            key="update_document_button",
        ):

            try:

                if updated_file.name != selected_document:
                    raise ValueError(
                        "The replacement file must have "
                        "the same name as the selected document."
                    )

                update_document(
                    user,
                    selected_document,
                    updated_file.getvalue(),
                )

                st.success(
                    f"{selected_document} was updated successfully."
                )

                st.rerun()

            except Exception as error:

                st.error(f"Update failed: {error}")

    st.divider()

    # --------------------------------------
    # Delete document
    # --------------------------------------

    st.subheader("Delete a Document")

    if documents:

        document_to_delete = st.selectbox(
            "Select a document to delete",
            [
                document["file_name"]
                for document in documents
            ],
            key="document_to_delete",
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this document.",
            key="confirm_document_delete",
        )

        if st.button(
            "Delete Document",
            disabled=not confirm_delete,
            key="delete_document_button",
        ):

            try:

                delete_document(
                    user,
                    document_to_delete,
                )

                st.success(
                    f"{document_to_delete} was deleted successfully."
                )

                st.rerun()

            except Exception as error:

                st.error(f"Delete failed: {error}")


# ==========================================
# Usage Analytics
# ==========================================

def show_usage_analytics(user):

    st.title("AI Usage Analytics")

    st.write(
        "Monitor the token consumption recorded "
        "by the AI assistant."
    )

    usage_file = DATA_DIR / "usage_logs.csv"

    if not usage_file.exists():

        st.info(
            "No AI usage records are available yet."
        )
        return

    try:

        usage_df = pd.read_csv(usage_file)

    except Exception as error:

        st.error(f"Unable to read usage records: {error}")
        return

    if usage_df.empty:

        st.info("No AI usage records are available yet.")
        return

    st.subheader("Usage Records")

    usage_summary = get_usage_summary()

    st.metric("Recorded Requests", len(usage_df))

    cost_metric_columns = st.columns(2)

    with cost_metric_columns[0]:
        st.metric(
            "Estimated API Cost (USD)",
            (
                f"${usage_summary['estimated_cost_usd']:.6f}"
                if usage_summary["estimated_cost_available"]
                else "Unavailable"
            ),
            help="Estimated from recorded token usage and configurable Gemini pricing."
        )

    with cost_metric_columns[1]:
        st.metric(
            "Cost Status",
            (
                "Available"
                if usage_summary["estimated_cost_available"]
                else "Incomplete"
            )
        )

    token_columns = [
        "input_tokens",
        "output_tokens",
        "thoughts_tokens",
        "total_tokens"
    ]

    if token_columns:

        metric_columns = st.columns(
            min(len(token_columns), 4)
        )

        for column, token_column in zip(
            metric_columns,
            token_columns,
        ):

            with column:
                st.metric(
                    token_column.replace("_", " ").title(),
                    (
                        f"{usage_summary[token_column]:,}"
                        if usage_summary[token_column] is not None
                        else "Unavailable"
                    ),
                )

    st.divider()

    st.dataframe(
        usage_df,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Estimated cost uses recorded input/output/thinking tokens and "
        "configurable Gemini model pricing. It is an estimate, not a "
        "billing invoice. Official Google pricing: "
        "https://ai.google.dev/gemini-api/docs/pricing"
    )

    if not usage_summary["estimated_cost_available"]:
        st.warning(
            "Estimated cost is unavailable because one or more records "
            "have missing token usage or no configured pricing."
        )


# ==========================================
# Admin Page Router
# ==========================================

def show_admin_dashboard(user, selected_page):

    if selected_page == "Overview":

        show_overview(user)

    elif selected_page == "Students":

        show_students(user)

    elif selected_page == "Instructors":

        show_instructors(user)

    elif selected_page == "Courses":

        show_courses(user)

    elif selected_page == "Documents":

        show_documents(user)

    elif selected_page == "Usage Analytics":

        show_usage_analytics(user)
