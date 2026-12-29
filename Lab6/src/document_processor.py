
from pathlib import Path

from pypdf import PdfReader
from docx import Document


SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}


def extract_text(file_path):
    """
    Extract text from a supported document.

    Supported formats: TXT, PDF, DOCX.
    Returns extracted text as a string.
    """

    file_path = Path(file_path)

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    # Extract text from TXT files
    if extension == ".txt":
        return file_path.read_text(encoding="utf-8")

    # Extract text from PDF files
    elif extension == ".pdf":
        reader = PdfReader(str(file_path))

        pages_text = []

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                pages_text.append(page_text)

        return "\n".join(pages_text)

    # Extract text from DOCX files
    elif extension == ".docx":
        document = Document(str(file_path))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(paragraphs)
