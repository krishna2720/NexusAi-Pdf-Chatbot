import pymupdf
def extract_text_from_pdf(pdf_path):
    pages = []
    with pymupdf.open(pdf_path) as pdf_document:
        for page_number, page in enumerate(pdf_document, start=1):
            page_text = page.get_text().strip()
            if page_text:
                pages.append({"page_number": page_number,"text": page_text})
    return pages