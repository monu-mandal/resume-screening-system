from pdf2image.exceptions import PDFInfoNotInstalledError
from docx import Document

from utils import pdf_parser


class FakePage:
    def __init__(self, text):
        self._text = text

    def extract_text(self):
        return self._text


class FakePdf:
    def __init__(self, pages):
        self.pages = pages

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_extract_text_from_pdf_handles_missing_poppler(monkeypatch):
    fake_pdf = FakePdf([FakePage(None)])
    monkeypatch.setattr(pdf_parser.pdfplumber, "open", lambda path: fake_pdf)

    def raise_poppler_error(*args, **kwargs):
        raise PDFInfoNotInstalledError()

    monkeypatch.setattr(pdf_parser, "convert_from_path", raise_poppler_error)

    result = pdf_parser.extract_text_from_pdf("dummy.pdf")

    assert result == ""


def test_extract_text_from_docx_includes_table_content(tmp_path):
    doc_path = tmp_path / "resume.docx"
    document = Document()
    document.add_paragraph("Summary")
    table = document.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    cell.text = "Experience with numpy and pandas and git"
    document.save(doc_path)

    result = pdf_parser.extract_text_from_docx(str(doc_path))

    assert "numpy" in result.lower()
    assert "pandas" in result.lower()
    assert "git" in result.lower()
