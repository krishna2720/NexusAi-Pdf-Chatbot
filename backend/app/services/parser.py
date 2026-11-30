import fitz  
def extract_text_from_pdf(pdf_path):
    pages = []
    pdf_document = fitz.open(pdf_path)
    page_number = 1
    for page in pdf_document:
        page_text = page.get_text()
        page_text = page_text.strip()
        if page_text != "":
            page_info = {"page_number": page_number,"text": page_text}
            pages.append(page_info)
        page_number = page_number + 1
    pdf_document.close()
    return pages
