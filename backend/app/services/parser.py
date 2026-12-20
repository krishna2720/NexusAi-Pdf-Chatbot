import pymupdf
from app.services.gemini import extract_text_from_page_image


def extract_text_from_pdf(pdf_path):
    pages = []
    with pymupdf.open(pdf_path) as pdf_document:
        for page_number, page in enumerate(pdf_document, start=1):
            page_text = page.get_text().strip()

            if len(page_text) < 30:
                pix = page.get_pixmap(dpi=300)
                page_text = extract_text_from_page_image(pix.tobytes("png"))

            if page_text:
                pages.append({"page_number": page_number,"text": page_text})
    return pages