NOT_FOUND_MESSAGE = (
    "I could not find the answer in the PDF. Please ask strictly from the PDF."
)

OCR_PROMPT = """
Extract all readable text from this scanned PDF page.

Rules:
- Preserve the original reading order and paragraph structure.
- Preserve headings, lists, numbers, names, dates, symbols, and punctuation.
- Do not summarize, translate, explain, or add information.
- Do not guess unreadable or blurred text.
- If text is unreadable, write [unreadable] at that position.
- Return only plain extracted text.
""".strip()

SUMMARIZE_PROMPT = """
Summarize the document using only the provided text.

Include:
- Main topic
- Important findings or decisions
- Key names, dates, numbers, and conclusions
- 5 to 8 concise bullet points

Rules:
- Do not use outside knowledge or invent missing information.
- Clearly state when required information is not available.
- Keep the summary factual and concise.
""".strip()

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