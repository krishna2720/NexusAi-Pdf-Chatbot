import os
from dotenv import load_dotenv
load_dotenv()
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

UPLOAD_FOLDER = "uploads"
MAX_FILE_SIZE_IN_BYTES = 20 * 1024 * 1024 

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_SIZE = 384  

 
CHUNK_SIZE = 800     
CHUNK_OVERLAP = 150   

# ---------- Qdrant / search settings ----------
COLLECTION_NAME = "pdf_chunks"
TOP_K = 4             # how many chunks we send to Gemini
MIN_SCORE = 0.20      # chunks less similar than this are ignored
print("GEMINI MODEL =", GEMINI_MODEL)