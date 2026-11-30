# AI PDF Chatbot

Upload a PDF, ask questions, get answers ONLY from that PDF.

## Project structure

```
ai-pdf-chatbot/
├── backend/
│   ├── app/
│   │   ├── main.py              starts FastAPI, CORS, registers routes
│   │   ├── config.py            all settings in one place
│   │   ├── routes/
│   │   │   ├── upload.py        POST /upload
│   │   │   └── ask.py           POST /ask
│   │   ├── services/
│   │   │   ├── parser.py        PDF -> text per page (PyMuPDF)
│   │   │   ├── chunker.py       text -> small chunks
│   │   │   ├── embedding.py     text -> vector (MiniLM)
│   │   │   ├── vector_store.py  save/search vectors (Qdrant)
│   │   │   ├── gemini.py        call Gemini 3.5 Flash lite
│   │   │   └── rag.py           connects everything in order
│   │   ├── utils/prompt.py      builds the prompt for Gemini
│   │   └── schemas/ask_schema.py
│   ├── uploads/                 saved PDFs
│   └── .env
|   |__requirements.txt
└── frontend/
    ├── src/
    │   ├── components/ (FileUpload.jsx, ChatBox.jsx, Message.jsx)
    │   ├── services/api.js
    │   ├── App.jsx, main.jsx, index.css
    ├── index.html, package.json, vite.config.js
    └── .env
```

## 1. Get your keys (free)

- **Qdrant Cloud**
- **Gemini api key**

## 2. Run the backend

```
cd backend
python -m venv venv
venv\Scripts\activate     
uvicorn app.main:app --reload

```
The first upload is slow because the embedding model (~90 MB) downloads once.

## 3. Run the frontend
```
cd frontend
npm run dev
```

