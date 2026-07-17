import logging
import pdfplumber
from pdf2image import convert_from_path
import pytesseract
from docx import Document
from config import TESSERACT_CMD, POPPLER_PATH

logger = logging.getLogger(__name__)

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


def extract_text_from_pdf(file_path):
    text_parts = []

    try:
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""

                if not page_text.strip():
                    try:
                        convert_kwargs = {
                            "first_page": page_num + 1,
                            "last_page": page_num + 1,
                        }
                        if POPPLER_PATH:
                            convert_kwargs["poppler_path"] = POPPLER_PATH

                        images = convert_from_path(file_path, **convert_kwargs)
                        if images:
                            page_text = pytesseract.image_to_string(images[0]) or ""
                    except Exception as exc:
                        logger.warning("OCR fallback failed for %s page %s: %s", file_path, page_num + 1, exc)
                        page_text = ""

                text_parts.append(page_text)
    except Exception as exc:
        logger.warning("Unable to extract text from PDF %s: %s", file_path, exc)
        return ""

    return "\n".join(text_parts)


def _collect_docx_text(element):
    parts = []
    if hasattr(element, "text"):
        text = (element.text or "").strip()
        if text:
            parts.append(text)

    if hasattr(element, "_children"):
        for child in element._children:
            parts.extend(_collect_docx_text(child))

    if hasattr(element, "rows"):
        for row in element.rows:
            for cell in row.cells:
                parts.extend(_collect_docx_text(cell))

    return parts


def extract_text_from_docx(file_path):
    doc = Document(file_path)
    text_parts = []
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            text_parts.append(paragraph.text.strip())

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                cell_text = "\n".join(part for part in _collect_docx_text(cell) if part)
                if cell_text.strip():
                    text_parts.append(cell_text.strip())

    return "\n".join(text_parts)