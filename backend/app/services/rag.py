from app.config import MIN_SCORE
from app.config import TOP_K

from app.services.chunker import create_chunks
from app.services.embedding import embed_one_text
from app.services.embedding import embed_texts
from app.services.gemini import ask_gemini
from app.services.parser import extract_text_from_pdf
from app.services.vector_store import reset_collection
from app.services.vector_store import save_chunks
from app.services.vector_store import search_similar
from app.utils.prompt import NOT_FOUND_MESSAGE
from app.utils.prompt import build_prompt

def index_pdf(pdf_path, filename):
    pages = extract_text_from_pdf(pdf_path)
    if len(pages) == 0:
        return 0
    chunks = create_chunks(pages)
    chunk_texts = []
    for chunk in chunks:
        chunk_texts.append(chunk["text"])
    vectors = embed_texts(chunk_texts)
    reset_collection()
    save_chunks(chunks, vectors, filename)
    return len(chunks)

def answer_question(question):
    question_vector = embed_one_text(question)
    results = search_similar(question_vector, TOP_K)
    good_results = []
    for result in results:
        if result["score"] >= MIN_SCORE:
            good_results.append(result)
    if len(good_results) == 0:
        return {"answer": NOT_FOUND_MESSAGE, "pages": []}
    prompt = build_prompt(good_results, question)
    answer_text = ask_gemini(prompt).strip()

    if answer_text == NOT_FOUND_MESSAGE:
        return {"answer": NOT_FOUND_MESSAGE, "pages": []}

    pages = []
    for result in good_results:
        page_number = result["page_number"]
        if page_number not in pages:
            pages.append(page_number)

    pages.sort()
    return {"answer": answer_text, "pages": pages}
