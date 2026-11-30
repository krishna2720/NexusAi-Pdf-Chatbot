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

EMBEDDING_MODEL_NAME = "gemini-embedding-001"
EMBEDDING_SIZE = 768

 
CHUNK_SIZE = 800     
CHUNK_OVERLAP = 150   

COLLECTION_NAME = "pdf_chunks_gemini_embedding_001_768"
TOP_K = 4             
MIN_SCORE = 0.20      
