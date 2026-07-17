from pdf2image.exceptions import PDFInfoNotInstalledError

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
