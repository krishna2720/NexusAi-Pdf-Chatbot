from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import FRONTEND_URL
from app.routes import ask
from app.routes import upload
app = FastAPI(title="AI PDF Cht")

# CORS: browsers block a website from calling a different website's API
# unless the API says "this website is allowed". These are the allowed ones.
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    FRONTEND_URL
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(upload.router)
app.include_router(ask.router)


@app.get("/")
def home():
    return {"message": "AI PDF Chatbot backend is running."}
