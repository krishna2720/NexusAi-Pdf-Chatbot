from app.config import CHUNK_OVERLAP
from app.config import CHUNK_SIZE
def split_text_into_chunks(text, chunk_size, overlap):
    chunks = []
    text_length = len(text)
    start = 0
    while start < text_length:
        end = start + chunk_size
        chunk_text = text[start:end]
        chunk_text = chunk_text.strip()
        if chunk_text != "":
            chunks.append(chunk_text)
        if end >= text_length:
            break
        start = end - overlap
    return chunks
def create_chunks(pages):
    all_chunks = []
    for page in pages:
        page_chunks = split_text_into_chunks(page["text"], CHUNK_SIZE, CHUNK_OVERLAP)
        for chunk_text in page_chunks:
            chunk_info = {
                "text": chunk_text,
                "page_number": page["page_number"]
            }
            all_chunks.append(chunk_info)
    return all_chunks
