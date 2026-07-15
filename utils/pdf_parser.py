import pdfplumber
from pdf2image import convert_from_path
import pytesseract
from docx import Document
from config import TESSERACT_CMD, POPPLER_PATH

pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


def extract_text_from_pdf(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            page_text = page.extract_text()

            if not page_text or page_text.strip() == "":
                images = convert_from_path(
                    file_path,
                    first_page=page_num + 1,
                    last_page=page_num + 1,
                    poppler_path=POPPLER_PATH
                )
                page_text = pytesseract.image_to_string(images[0])

            text = text + page_text
    return text


def extract_text_from_docx(file_path):
    doc = Document(file_path)
    text = ""
    for paragraph in doc.paragraphs:
        text = text + paragraph.text + "\n"
    return text