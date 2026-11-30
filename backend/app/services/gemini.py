from google import genai

from app.config import GEMINI_API_KEY, GEMINI_MODEL
from app.utils.prompt import NOT_FOUND_MESSAGE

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