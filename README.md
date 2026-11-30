# NexusChat PDF

Ask questions about an uploaded PDF and get answers grounded in that document, with page references. The app extracts PDF text, finds relevant passages using embeddings and Qdrant, then sends those passages to Gemini to draft an answer.

> **Demo-project limitation:** the app has no user accounts or per-user document isolation. There is one shared Qdrant collection, and each successful PDF upload replaces its contents. Do not use this deployment for confidential documents or as a multi-user production service.

## Features

- Upload text-based PDFs up to **20 MB**
- Ask questions about the currently indexed PDF
- See source page numbers with answers
- Retrieve relevant passages from Qdrant before calling Gemini
- Reject questions when no relevant passage is found

Scanned/image-only PDFs are not supported because OCR is not implemented.

## Models and versions

| Purpose | Model / version | Where it is configured |
| --- | --- | --- |
| Answer generation | Google Gemini model ID: `gemini-3.5-flash-lite` | `GEMINI_MODEL` in `backend/app/config.py`; can be overridden with an environment variable |
| Text embeddings | Google Gemini model: `gemini-embedding-001` | `EMBEDDING_MODEL_NAME` in `backend/app/config.py` |
| Embedding vector size | `768` dimensions | `EMBEDDING_SIZE` in `backend/app/config.py`; sent as `output_dimensionality` |

The Gemini model ID above is the project's configured default. If Google no longer makes that model available to your API key, set `GEMINI_MODEL` to a currently supported Gemini model ID.

### Application and package versions

- Frontend lockfile: React **18.3.1**, React DOM **18.3.1**, Vite **5.4.21**, and `@vitejs/plugin-react` **4.7.0**. Runtime used locally: Node.js **24.7.0**, npm **11.5.1**.
- Backend environment used locally: Python **3.13.7**; FastAPI **0.165.0**, Uvicorn **0.55.0**, `python-multipart` **0.0.34**, `python-dotenv` **1.2.4**, PyMuPDF **2.2**, `qdrant-client` **1.20.0**, and `google-genai` **3.6.1**.
- **Important:** the backend versions above describe the current local environment, not a lockfile. `backend/requirements.txt` does not pin exact versions for most packages, so a fresh local or Render install can resolve different versions. Only `qdrant-client` declares a minimum (`>=1.10`).

## How it works

1. **Upload:** PyMuPDF extracts text page by page.
2. **Index:** text is split into chunks, sent to Gemini for 768-dimensional embeddings, and stored with page numbers in Qdrant.
3. **Ask:** the question is embedded and Qdrant returns the four most relevant chunks.
4. **Answer:** chunks above the similarity threshold are sent to Gemini. If none are relevant, the app returns its not-found response instead.

## Requirements

- Python **3.13** (the version used by the local development environment)
- Node.js and npm
- A [Qdrant Cloud](https://cloud.qdrant.io/) cluster and its URL/API key
- A [Google AI Studio](https://aistudio.google.com/) API key with access to the configured Gemini model

## Run locally

### 1. Configure the backend

In `backend`, create a `.env` file with your own credentials:

```env
QDRANT_URL=https://your-cluster-url
QDRANT_API_KEY=your-qdrant-api-key
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-3.5-flash-lite
FRONTEND_URL=http://localhost:5173
```

Do not commit `.env` or paste API keys into source code.

### 2. Install and start the backend

From the repository root on Windows PowerShell:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`; interactive API documentation is at `http://127.0.0.1:8000/docs`.

### 3. Install and start the frontend

In a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite (normally `http://localhost:5173`). The frontend uses `http://127.0.0.1:8000` as its local API default. To use a different backend, create `frontend/.env` and set `VITE_API_URL` to the backend base URL, without a trailing slash.

The first PDF upload can take longer because the backend sends the document's text chunks to the Gemini embedding API.

## Deploy: Render backend + Vercel frontend

Deploy the backend and frontend as **two separate services**. The frontend is a static Vite site; the Python API and embedding model belong on a Python web service.

### Before deploying

1. Push the repository to GitHub.
2. Create a Qdrant Cloud cluster and copy its cluster URL and API key.
3. Create a Gemini API key in Google AI Studio.
4. Keep these keys private. Add them only in the hosting provider's environment-variable settings.

### A. Deploy the backend to Render

1. In Render, choose **New → Web Service** and connect this repository.
2. Set:

   | Render setting | Value |
   | --- | --- |
   | Root Directory | `backend` |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

3. Add these environment variables in the Render service's **Environment** settings:

   | Key | Value |
   | --- | --- |
   | `QDRANT_URL` | Your Qdrant cluster URL |
   | `QDRANT_API_KEY` | Your Qdrant API key |
   | `GEMINI_API_KEY` | Your Google AI Studio API key |
   | `GEMINI_MODEL` | `gemini-3.5-flash-lite` (or a Gemini model ID available to your key) |
   | `FRONTEND_URL` | Your Vercel production URL; set this after deploying the frontend |

   Render supplies `$PORT`; do not hard-code a port.

4. Deploy the service. When it is live, copy its public base URL, for example `https://your-service.onrender.com` (no trailing slash). Visiting that URL should return a JSON message saying the backend is running.

### B. Deploy the frontend to Vercel

1. In Vercel, choose **Add New → Project** and import the same GitHub repository.
2. Configure the project:

   | Vercel setting | Value |
   | --- | --- |
   | Root Directory | `frontend` |
   | Framework Preset | `Vite` |
   | Build Command | `npm run build` |
   | Output Directory | `dist` |

3. Add this environment variable in Vercel's project settings:

   | Key | Value |
   | --- | --- |
   | `VITE_API_URL` | Your Render backend base URL, e.g. `https://your-service.onrender.com` (no trailing slash) |

4. Deploy and copy the Vercel production URL.

### C. Connect the two services

1. In Render, set `FRONTEND_URL` to the Vercel production URL (for example `https://your-app.vercel.app`, with no trailing slash).
2. Save the setting and redeploy/restart the Render service so CORS allows the deployed frontend.
3. If you change `VITE_API_URL` on Vercel, redeploy the frontend: Vite reads it at build time.
4. Open the Vercel site, upload a small text-based PDF, and ask a question whose answer appears in it.

Use the exact public origins, including `https://`, in both settings. A Vercel preview URL is different from the production URL; the current backend CORS configuration allows the one origin configured as `FRONTEND_URL`.

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Backend health message |
| `POST` | `/upload` | Upload and index a PDF (`multipart/form-data`, field name `file`) |
| `POST` | `/ask` | Ask a question (`{"question": "..."}`) |
| `GET` | `/docs` | Interactive FastAPI documentation |

## Important deployment notes

- **Memory:** embeddings are generated through the Gemini API, so the backend does not load PyTorch or a local sentence-transformer model. This substantially reduces backend memory use, but a 512 MB instance can still run out of memory while parsing large PDFs.
- **Cold starts:** free hosting plans may sleep when idle. The first request after a sleep can take longer.
- **Ephemeral files:** Render's local filesystem may be cleared on restart/redeploy. Uploaded PDFs are written to local disk, but the vectors live in Qdrant.
- **One shared PDF:** every successful upload resets the shared `pdf_chunks_gemini_embedding_001_768` collection. A later upload replaces the document for everyone using this deployment.
- **Re-index after embedding changes:** after deploying this Gemini embedding setup, upload the PDF again. Its new collection is separate from the previous local-model vectors.
- **No accounts or access control:** anyone who can reach the public site can use its upload and question endpoints. Do not upload sensitive files.
- **Model/API access:** Gemini model availability, quota, and billing depend on your Google AI Studio account and may change.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Browser reports a CORS error | Confirm Render's `FRONTEND_URL` exactly matches the deployed Vercel origin, then restart/redeploy the backend. |
| Frontend still calls localhost | Set Vercel's `VITE_API_URL` to the Render URL and redeploy. |
| Qdrant authentication/connection error | Check `QDRANT_URL` and `QDRANT_API_KEY` in Render. |
| Gemini authentication, model, or quota error | Check `GEMINI_API_KEY`, `GEMINI_MODEL`, and the model access/quota on your Google account. |
| `python-multipart` error | Install backend dependencies from `backend/requirements.txt`. |
| Upload times out or service runs out of memory | Try a smaller PDF and a backend instance with more RAM; embedding runs on the backend. |
| PDF upload succeeds but answer is not found | The PDF may be scanned/image-only, the answer may not be in its text, or the relevant passage may not pass the similarity threshold. |

## Repository layout

```text
backend/
  app/
    routes/       Upload and question API routes
    services/     PDF parsing, chunking, embeddings, Qdrant, Gemini, RAG
    config.py     Model IDs, limits, and environment-based settings
  requirements.txt
frontend/
  src/
    components/   Upload and chat UI
    services/     Backend API requests
  package.json
  package-lock.json
```
