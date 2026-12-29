
import pandas as pd
from pathlib import Path

from src.document_processor import extract_text, SUPPORTED_EXTENSIONS
from src.auth import require_authenticated_role, ADMIN_ROLE


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DOCUMENTS_DIR = Path(__file__).resolve().parent.parent / "documents"


def _require_admin(user):
    """Ensure that the current user is an authenticated admin."""
    require_authenticated_role(user, [ADMIN_ROLE])


def get_all_students(user):
    """Return all registered students to an authenticated admin."""

    _require_admin(user)

    students = pd.read_csv(DATA_DIR / "students.csv")
    return students.to_dict(orient="records")


def get_all_instructors(user):
    """Return all registered instructors to an authenticated admin."""

    _require_admin(user)

    instructors = pd.read_csv(DATA_DIR / "instructors.csv")
    return instructors.to_dict(orient="records")


def get_all_courses(user):
    """Return all available courses to an authenticated admin."""

    _require_admin(user)

    courses = pd.read_csv(DATA_DIR / "courses.csv")
    return courses.to_dict(orient="records")


def get_admin_overview(user):
    """Return university statistics to an authenticated admin."""

    _require_admin(user)

    students = pd.read_csv(DATA_DIR / "students.csv")
    instructors = pd.read_csv(DATA_DIR / "instructors.csv")
    courses = pd.read_csv(DATA_DIR / "courses.csv")
    admins = pd.read_csv(DATA_DIR / "admins.csv")
    enrollments = pd.read_csv(DATA_DIR / "enrollments.csv")

    return {
        "total_students": len(students),
        "total_instructors": len(instructors),
        "total_courses": len(courses),
        "total_admins": len(admins),
        "total_enrollments": len(enrollments),
    }


def get_all_documents(user):
    """Return metadata for supported university documents."""

    _require_admin(user)

    documents = []

    if not DOCUMENTS_DIR.exists():
        return documents

    for file_path in DOCUMENTS_DIR.iterdir():
        if (
            file_path.is_file()
            and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
        ):
            documents.append({
                "file_name": file_path.name,
                "file_type": file_path.suffix.lower(),
                "file_size": file_path.stat().st_size,
            })

    return documents


def add_document(user, file_name, file_content):
    """Allow an authenticated admin to add a university document."""

    _require_admin(user)

    if not isinstance(file_content, bytes) or not file_content:
        raise ValueError("File content must be non-empty bytes.")

    if (
        not file_name
        or Path(file_name).name != file_name
        or file_name in {".", ".."}
    ):
        raise ValueError("Invalid file name.")

    extension = Path(file_name).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

    file_path = DOCUMENTS_DIR / file_name

    if file_path.exists():
        raise FileExistsError(
            "A document with this name already exists."
        )

    try:
        file_path.write_bytes(file_content)

        extracted_text = extract_text(file_path)

        if not extracted_text.strip():
            raise ValueError(
                "The document contains no readable text."
            )

    except Exception as error:
        if file_path.exists():
            file_path.unlink()

        if isinstance(error, ValueError):
            raise

        raise ValueError(
            "The uploaded document could not be processed."
        ) from error

    return True


def update_document(user, file_name, file_content):
    """Allow an authenticated admin to update an existing document."""

    _require_admin(user)

    if not isinstance(file_content, bytes) or not file_content:
        raise ValueError("File content must be non-empty bytes.")

    if (
        not file_name
        or Path(file_name).name != file_name
        or file_name in {".", ".."}
    ):
        raise ValueError("Invalid file name.")

    extension = Path(file_name).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    file_path = DOCUMENTS_DIR / file_name

    if not file_path.is_file():
        raise FileNotFoundError("Document does not exist.")

    temporary_path = file_path.with_name(
        f".{file_path.stem}.tmp{file_path.suffix}"
    )

    try:
        temporary_path.write_bytes(file_content)

        extracted_text = extract_text(temporary_path)

        if not extracted_text.strip():
            raise ValueError(
                "The document contains no readable text."
            )

        temporary_path.replace(file_path)

    except Exception as error:
        if temporary_path.exists():
            temporary_path.unlink()

        if isinstance(error, ValueError):
            raise

        raise ValueError(
            "The updated document could not be processed."
        ) from error

    return True


def delete_document(user, file_name):
    """Allow an authenticated admin to delete an existing document."""

    _require_admin(user)

    if (
        not file_name
        or Path(file_name).name != file_name
        or file_name in {".", ".."}
    ):
        raise ValueError("Invalid file name.")

    extension = Path(file_name).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    file_path = DOCUMENTS_DIR / file_name

    if not file_path.is_file():
        raise FileNotFoundError("Document does not exist.")

    file_path.unlink()

    return True
