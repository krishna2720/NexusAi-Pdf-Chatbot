# NexusChat PDF

Upload a PDF and ask questions about it. The app searches the PDF's text and asks Gemini to answer using the matching parts.

## What the app uses

| Part | Technology or model |
| --- | --- |
| Frontend | React 18, Vite 5 |
| Backend API | Python, FastAPI, Uvicorn |
| PDF text extraction | PyMuPDF |
| Text embeddings | Google Gemini `gemini-embedding-001` |
| Answer generation | Gemini model set by `GEMINI_MODEL` (default: `gemini-3.5-flash-lite`) |
| Vector database | Qdrant |

Gemini creates embeddings with **768 numbers** per text chunk. The backend sends embedding requests to Google's API; it does not load a local PyTorch or Sentence Transformers model.

This repository currently uses `gemini-embedding-001`. Google's [embedding guide](https://ai.google.dev/gemini-api/docs/embeddings) also documents the newer multimodal `gemini-embedding-2` model. The code has not been switched to it: this app expects one separate vector per PDF chunk, while `gemini-embedding-2` handles multiple inputs differently. Do not change only the model name; the embedding flow and Qdrant collection would also need to be updated and re-indexed.

Backend packages are listed in `backend/requirements.txt`. Their versions are not pinned there, so new installs may get newer compatible versions. Frontend versions are declared in `frontend/package.json` and locked in `frontend/package-lock.json`.

## How it works

1. The backend checks the PDF and extracts its text, page by page.
2. It splits the text into chunks of about 800 characters, with 150 characters overlapping between nearby chunks.
3. Gemini turns each chunk into a 768-number embedding. The backend sends chunks in groups of up to 100.
4. Qdrant stores the embeddings and their text/page details.
5. When someone asks a question, Gemini embeds the question and Qdrant finds up to four similar chunks.
6. Gemini uses those chunks to write an answer. If no chunk is similar enough, the app says the answer was not found in the PDF.

The app handles text-based PDFs and scanned/image-only PDFs. PyMuPDF extracts normal text directly. If a page has too little text, the page is rendered as a high-resolution image and Gemini performs OCR. The upload limit is 20 MB.

## UUID and database: simple explanation

**This project does not use UUIDs.** Each Qdrant point gets a simple integer ID: `0`, `1`, `2`, and so on. These IDs start over when a new PDF is indexed.

Qdrant is the app's only database. There is no SQL, MongoDB, or separate user database. It stores one point for each text chunk:

| Stored value | Example | Why it is stored |
| --- | --- | --- |
| Point ID | `0` | Identifies this chunk in Qdrant; it is an integer, not a UUID |
| Vector | 768 numbers | Lets Qdrant find chunks with meaning similar to a question |
| `text` | Text from the PDF | Gives Gemini the matching passage to answer from |
| `page_number` | `3` | Lets the app show which PDF page the answer came from |
| `filename` | `notes.pdf` | Records the source PDF's filename |

The collection name is `pdf_chunks_gemini_embedding_001_768`.

The original PDF is saved temporarily in `backend/uploads/`; it is **not** stored in Qdrant. Render's local files can disappear after a restart or redeploy. Chat messages stay in the browser and are not saved to a database.

**Only one shared PDF is indexed at a time.** When a PDF is successfully indexed, the app deletes and recreates its Qdrant collection. That replaces the previous PDF for everyone using this deployment. There are no user accounts or per-user collections.

### Why can localhost and the Vercel site both show answers?

The local website at `http://localhost:5173` sends API requests to the local backend at `http://127.0.0.1:8000`. The Vercel website sends requests to the Render backend configured by `VITE_API_URL`. These are separate backend instances, but they can still point to the **same Qdrant database** if their `QDRANT_URL` and `QDRANT_API_KEY` settings are the same.

If both backends use the same Qdrant collection, an upload from either website replaces the indexed PDF for both. A chat answer already visible in a browser stays on that page; it does not prove that the PDF is still indexed. To keep the two deployments separate, configure them to use separate Qdrant databases.

This project does not yet isolate documents for different users. A multi-user version needs a document/session ID on upload, stores that ID with each chunk, and filters every search by it. A real production app should also authenticate users and check that each document belongs to the requesting user.

## What you need

- Python 3.13 recommended for local development
- Node.js and npm
- A Qdrant Cloud cluster, its URL, and its API key
- A Google AI Studio API key with access to the configured Gemini models

Do not commit API keys or put them in frontend variables. Only `VITE_API_URL` belongs in Vercel; keep Gemini and Qdrant keys on the backend.

## Run locally on Windows

### 1. Set up backend environment variables

Create `backend/.env`:

```env
QDRANT_URL=https://your-qdrant-cluster-url
QDRANT_API_KEY=your-qdrant-api-key
GEMINI_API_KEY=your-google-ai-studio-api-key
GEMINI_MODEL=gemini-3.5-flash-lite
FRONTEND_URL=http://localhost:5173
```

### 2. Install and start the backend

From the repository folder in PowerShell:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The backend runs at `http://127.0.0.1:8000`. Its interactive API page is at `http://127.0.0.1:8000/docs`.

### 3. Install and start the frontend

Open a second PowerShell terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite, normally `http://localhost:5173`. Locally, the frontend already defaults to `http://127.0.0.1:8000`; no frontend `.env` file is needed.

## Deploy the backend to Render

Create a **Web Service** from this GitHub repository and use:

| Render setting | Value |
| --- | --- |
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

Add these in the Render service's **Environment** settings:

| Name | Value |
| --- | --- |
| `QDRANT_URL` | Your Qdrant cluster URL |
| `QDRANT_API_KEY` | Your Qdrant API key |
| `GEMINI_API_KEY` | Your Google AI Studio API key |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite`, or another model available to your API key |
| `FRONTEND_URL` | Your Vercel site origin, such as `https://your-app.vercel.app` |

Render provides `$PORT`; do not set a fixed port in the start command. After deploying, opening the Render service's root URL should show a JSON message that the backend is running.

## Deploy the frontend to Vercel

Create a Vercel project from the same GitHub repository:

| Vercel setting | Value |
| --- | --- |
| Root Directory | `frontend` |
| Framework Preset | `Vite` |
| Build Command | `npm run build` |
| Output Directory | `dist` |

Add this Vercel environment variable:

| Name | Value |
| --- | --- |
| `VITE_API_URL` | Your Render backend URL, such as `https://your-service.onrender.com` |

Use the base URL only—do not add `/docs`, `/upload`, or a trailing slash. Deploy the site. If you change `VITE_API_URL`, redeploy Vercel because Vite reads it while building.

After you know your Vercel URL, set Render's `FRONTEND_URL` to that exact origin and redeploy/restart the backend. The backend also allows Vercel preview subdomains for CORS.

## API routes

| Method | Route | What it does |
| --- | --- | --- |
| `GET` | `/` | Checks that the backend is running |
| `POST` | `/upload` | Uploads and indexes a PDF; form field name is `file` |
| `POST` | `/ask` | Accepts JSON like `{"question":"What is this PDF about?"}` |
| `GET` | `/docs` | Opens FastAPI's interactive API page |

## Important notes

- After deploying the Gemini embedding setup, upload the PDF again. The new Qdrant collection starts empty; old model vectors are not reused.
- Embedding and answer generation both use the Gemini API. Requests use your Google account's access, quota, and billing limits.
- Using Gemini embeddings removes the large local model from Render, which helps with memory. However, a 512 MB instance can still run out of memory with large PDFs.
- Free hosting may sleep when idle, so the first request after a quiet period can be slow.
- The public demo has no login or access control. Anyone who can reach it can upload a PDF, and their upload replaces the shared indexed document. Do not upload confidential PDFs.

## Common problems

| Problem | Check |
| --- | --- |
| Browser says it cannot reach the server | Confirm Vercel's `VITE_API_URL` is the Render base URL, then redeploy Vercel. |
| Browser shows a CORS error | Confirm Render's `FRONTEND_URL` matches the Vercel site origin, then restart/redeploy Render. |
| Qdrant connection or authentication error | Check `QDRANT_URL` and `QDRANT_API_KEY` on Render. |
| Gemini model or API-key error | Check `GEMINI_API_KEY`, `GEMINI_MODEL`, and model access in Google AI Studio. |
| PDF has no readable text | It may be a page with a poor scan or protected PDF. OCR fallback could not extract readable text. |
| Render restarts during a large upload | Try a smaller PDF or use a backend instance with more memory. |
