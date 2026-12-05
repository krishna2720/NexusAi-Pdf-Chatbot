NOT_FOUND_MESSAGE = (
    "I could not find the answer in the PDF. Please ask strictly from the PDF."
)

def build_prompt(chunks: list[dict], question: str) -> str:
    context_text = "\n\n".join(
        f"[Page {chunk['page_number']}]\n{chunk['text'].strip()}"
        for chunk in chunks
    )
    return (
        "You are a PDF question-answering assistant.\n"
        "Answer the question using ONLY the context provided from the PDF above.\n"
        "Do not use any outside knowledge or assumptions.\n"
        f"If the answer is not clearly stated in the context, reply with this exact message:\n{NOT_FOUND_MESSAGE}\n"
        "Keep the response clear, accurate, and concise.\n\n"
        f"CONTEXT FROM PDF:\n{context_text}\n\n"
        f"QUESTION:\n{question.strip()}\n\n"
        "ANSWER:"
    )