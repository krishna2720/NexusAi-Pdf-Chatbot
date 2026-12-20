from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY, GEMINI_MODEL
from app.utils.prompt import NOT_FOUND_MESSAGE, OCR_PROMPT

_client = None

def get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client

def ask_gemini(prompt: str) -> str:
    client = get_client()
    model_name = (GEMINI_MODEL if GEMINI_MODEL.startswith("models/") else f"models/{GEMINI_MODEL}")

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
    )

    return response.text.strip() if response.text else NOT_FOUND_MESSAGE


def extract_text_from_page_image(image_bytes: bytes) -> str:
    client = get_client()
    model_name = (GEMINI_MODEL if GEMINI_MODEL.startswith("models/") else f"models/{GEMINI_MODEL}")

    response = client.models.generate_content(
        model=model_name,
        contents=[
            OCR_PROMPT,
            types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
        ],
    )

    return response.text.strip() if response.text else ""