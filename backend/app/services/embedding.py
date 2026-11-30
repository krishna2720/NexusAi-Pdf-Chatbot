from google import genai
from google.genai import types

from app.config import EMBEDDING_MODEL_NAME
from app.config import EMBEDDING_SIZE
from app.config import GEMINI_API_KEY

_client: genai.Client | None = None
_BATCH_SIZE = 100


def get_client() -> genai.Client:
    global _client
    if _client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is required to generate embeddings.")
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def embed_texts(texts: list[str],task_type: str = "RETRIEVAL_DOCUMENT",) -> list[list[float]]:
    if not texts:
        return []

    client = get_client()
    vectors = []
    for start in range(0, len(texts), _BATCH_SIZE):
        batch = texts[start : start + _BATCH_SIZE]
        response = client.models.embed_content(
            model=EMBEDDING_MODEL_NAME,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBEDDING_SIZE,
            ),
        )
        vectors.extend(embedding.values for embedding in response.embeddings)

    return vectors


def embed_one_text(text: str) -> list[float]:
    return embed_texts([text], task_type="RETRIEVAL_QUERY")[0]
