from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import FRONTEND_URL
from app.routes import ask, upload

app = FastAPI(title="Nexuspdfbot")

clean_frontend_url = FRONTEND_URL.rstrip("/") if FRONTEND_URL else ""

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

if clean_frontend_url:
    allowed_origins.append(clean_frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(ask.router)

@app.get("/")
def home():
    return {"message": "AI PDF Chatbot backend is running."}