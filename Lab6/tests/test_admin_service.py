
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.auth import authenticate_user

from src.admin_service import (
    get_all_students,
    get_all_instructors,
    get_all_courses,
    get_admin_overview,
    get_all_documents,
    add_document,
    update_document,
    delete_document,
)


@pytest.fixture
def admin_user():
    return authenticate_user(
        "admin1@university.edu",
        "Admin@123",
        "admin",
    )


@pytest.fixture
def student_user():
    return authenticate_user(
        "student1@university.edu",
        "Student@123",
        "student",
    )


@pytest.fixture
def instructor_user():
    return authenticate_user(
        "instructor1@university.edu",
        "Teacher@123",
        "instructor",
    )


# -------------------------
# Admin read operations
# -------------------------

def test_get_all_students(admin_user):
    students = get_all_students(admin_user)

    assert len(students) == 16
    assert students[0]["student_id"] == "STU001"


def test_get_all_instructors(admin_user):
    instructors = get_all_instructors(admin_user)

    assert len(instructors) == 4
    assert instructors[0]["instructor_id"] == "INS001"


def test_get_all_courses(admin_user):
    courses = get_all_courses(admin_user)

    assert len(courses) == 16
    assert courses[0]["course_id"] == "CS101"


def test_admin_overview(admin_user):
    overview = get_admin_overview(admin_user)

    assert overview["total_students"] == 16
    assert overview["total_instructors"] == 4
    assert overview["total_courses"] == 16
    assert overview["total_admins"] == 2
    assert overview["total_enrollments"] == 64


def test_get_all_documents(admin_user):
    documents = get_all_documents(admin_user)

    assert isinstance(documents, list)
    assert len(documents) == 5

    file_names = [doc["file_name"] for doc in documents]

    assert "academic_policies.txt" in file_names
    assert "academic_calendar.txt" in file_names

    for doc in documents:
        assert doc["file_type"] in {".txt", ".pdf", ".docx"}
        assert doc["file_size"] > 0


# -------------------------
# Add document tests
# -------------------------

def test_add_document_success(admin_user, tmp_path, monkeypatch):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    file_content = b"Dreams University New Policy"

    result = add_document(
        admin_user,
        "new_policy.txt",
        file_content,
    )

    assert result is True
    assert (tmp_path / "new_policy.txt").read_bytes() == file_content


def test_add_document_rejects_unsupported_format(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    with pytest.raises(ValueError, match="Unsupported file format"):
        add_document(admin_user, "file.xlsx", b"Some content")


def test_add_document_rejects_duplicate_name(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    existing_file = tmp_path / "policy.txt"
    existing_file.write_text(
        "Existing policy",
        encoding="utf-8",
    )

    with pytest.raises(FileExistsError):
        add_document(admin_user, "policy.txt", b"New policy")


def test_add_document_rejects_invalid_filename(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    with pytest.raises(ValueError, match="Invalid file name"):
        add_document(admin_user, "../outside.txt", b"Some content")


def test_add_document_rejects_empty_content(admin_user):
    with pytest.raises(ValueError, match="non-empty bytes"):
        add_document(admin_user, "empty.txt", b"")


# -------------------------
# Update document tests
# -------------------------

def test_update_document_success(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    file_path = tmp_path / "policy.txt"
    file_path.write_text(
        "Old policy",
        encoding="utf-8",
    )

    result = update_document(
        admin_user,
        "policy.txt",
        b"Updated policy",
    )

    assert result is True
    assert file_path.read_text(encoding="utf-8") == "Updated policy"


def test_update_document_rejects_missing_file(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    with pytest.raises(FileNotFoundError):
        update_document(admin_user, "missing.txt", b"New content")


def test_update_document_rejects_unsupported_format(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    with pytest.raises(ValueError, match="Unsupported file format"):
        update_document(admin_user, "policy.xlsx", b"New content")


def test_update_document_rejects_invalid_content(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    file_path = tmp_path / "policy.txt"
    file_path.write_text(
        "Original policy",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="non-empty bytes"):
        update_document(admin_user, "policy.txt", b"")

    assert file_path.read_text(encoding="utf-8") == "Original policy"


def test_update_document_preserves_old_file_if_new_content_is_invalid(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    file_path = tmp_path / "policy.txt"
    file_path.write_text(
        "Original policy",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        update_document(
            admin_user,
            "policy.txt",
            b"\xff\xfe",
        )

    assert file_path.read_text(encoding="utf-8") == "Original policy"


# -------------------------
# Delete document tests
# -------------------------

def test_delete_document_success(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    file_path = tmp_path / "policy.txt"
    file_path.write_text(
        "University policy",
        encoding="utf-8",
    )

    result = delete_document(admin_user, "policy.txt")

    assert result is True
    assert not file_path.exists()


def test_delete_document_rejects_missing_file(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    with pytest.raises(FileNotFoundError):
        delete_document(admin_user, "missing.txt")


def test_delete_document_rejects_unsupported_format(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    with pytest.raises(ValueError, match="Unsupported file format"):
        delete_document(admin_user, "file.xlsx")


def test_delete_document_rejects_invalid_filename(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    with pytest.raises(ValueError, match="Invalid file name"):
        delete_document(admin_user, "../outside.txt")


def test_delete_document_does_not_delete_directories(
    admin_user, tmp_path, monkeypatch
):
    from src import admin_service

    monkeypatch.setattr(
        admin_service,
        "DOCUMENTS_DIR",
        tmp_path,
    )

    directory = tmp_path / "folder.txt"
    directory.mkdir()

    with pytest.raises(FileNotFoundError):
        delete_document(admin_user, "folder.txt")

    assert directory.exists()


# -------------------------
# Role-based access tests
# -------------------------

@pytest.mark.parametrize(
    "operation",
    [
        get_all_students,
        get_all_instructors,
        get_all_courses,
        get_admin_overview,
        get_all_documents,
    ],
)
def test_student_cannot_access_admin_read_operations(
    operation, student_user
):
    with pytest.raises(PermissionError):
        operation(student_user)


@pytest.mark.parametrize(
    "operation",
    [
        get_all_students,
        get_all_instructors,
        get_all_courses,
        get_admin_overview,
        get_all_documents,
    ],
)
def test_instructor_cannot_access_admin_read_operations(
    operation, instructor_user
):
    with pytest.raises(PermissionError):
        operation(instructor_user)


def test_unauthenticated_user_cannot_access_admin():
    with pytest.raises(PermissionError):
        get_admin_overview(None)


def test_student_cannot_add_document(student_user):
    with pytest.raises(PermissionError):
        add_document(
            student_user,
            "test.txt",
            b"Test content",
        )


def test_instructor_cannot_update_document(instructor_user):
    with pytest.raises(PermissionError):
        update_document(
            instructor_user,
            "test.txt",
            b"Updated content",
        )


def test_student_cannot_delete_document(student_user):
    with pytest.raises(PermissionError):
        delete_document(student_user, "test.txt")


def test_unauthenticated_user_cannot_add_document():
    with pytest.raises(PermissionError):
        add_document(None, "test.txt", b"Test content")
