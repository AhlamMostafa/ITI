
import sys
from pathlib import Path
from reportlab.pdfgen import canvas

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pytest

from docx import Document
from pypdf import PdfWriter

from src.document_processor import extract_text


def test_extract_text_from_txt(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "Dreams University",
        encoding="utf-8"
    )

    result = extract_text(file_path)

    assert result == "Dreams University"


def test_extract_text_from_docx(tmp_path):
    file_path = tmp_path / "sample.docx"

    document = Document()
    document.add_paragraph("Dreams University")
    document.add_paragraph("Computer Science Department")
    document.save(file_path)

    result = extract_text(file_path)

    assert "Dreams University" in result
    assert "Computer Science Department" in result


def test_extract_text_from_pdf(tmp_path):
    file_path = tmp_path / "sample.pdf"

    pdf = canvas.Canvas(str(file_path))
    pdf.drawString(72, 720, "Dreams University")
    pdf.drawString(72, 700, "Computer Science Department")
    pdf.save()

    result = extract_text(file_path)

    assert "Dreams University" in result
    assert "Computer Science Department" in result


def test_unsupported_file_format(tmp_path):
    file_path = tmp_path / "sample.xlsx"
    file_path.write_text("Sample content")

    with pytest.raises(ValueError):
        extract_text(file_path)


def test_missing_file():
    file_path = PROJECT_ROOT / "documents" / "missing.txt"

    with pytest.raises(FileNotFoundError):
        extract_text(file_path)
