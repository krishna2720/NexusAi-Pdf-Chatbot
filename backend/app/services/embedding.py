from sentence_transformers import SentenceTransformer
from app.config import EMBEDDING_MODEL_NAME
embedding_model = None
def load_model():
    global embedding_model
    if embedding_model is None:
        embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return embedding_model         #first upload is slow 
def embed_texts(texts):
    model = load_model()
    vectors = model.encode(texts)
    return vectors.tolist()
def embed_one_text(text):
    vectors = embed_texts([text])
    return vectors[0]
