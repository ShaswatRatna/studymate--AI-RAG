# StudyMate AI — RAG Based Academic Assistant

An intelligent study assistant that answers questions from a student's own
uploaded course materials (PDFs, notes, papers) using Retrieval-Augmented
Generation — every answer is grounded in the student's documents and cited
back to the source file and page, instead of generating unsupported answers.

> **Status:** All 10 phases complete. Backend is fully tested (29 passing
> tests, including a real end-to-end upload → RAG → cited-answer flow).
> Frontend builds cleanly. See "What's genuinely verified vs. what needs
> your API keys" below — this matters, read it before deploying.

## Features

- **Auth** — JWT-based register/login, bcrypt password hashing
- **Document upload** — PDF, DOCX, TXT with automatic text extraction, cleaning, and chunking
- **RAG pipeline** — semantic search over your own notes via FAISS + sentence-transformer embeddings
- **Chat with citations** — every answer names the source file and page it came from
- **Difficulty levels** — beginner / intermediate / advanced explanations
- **Study tools** — AI summarizer, quiz generator (MCQ/short/long answer), flashcard generator
- **Chat history** — persisted per user in MongoDB
- **Modern UI** — React + Tailwind, dark mode, drag-and-drop upload, citation chips styled as highlighter tabs

## Tech stack

| Layer        | Choice                                                          |
|--------------|-------------------------------------------------------------------|
| Frontend     | React 18, React Router, Tailwind CSS, Vite                        |
| Backend      | Python 3.11, FastAPI                                                |
| RAG          | Custom pipeline (LangChain text splitters), no framework lock-in      |
| LLM          | OpenAI GPT / Google Gemini (pluggable; template fallback if no key set) |
| Embeddings   | HuggingFace Sentence Transformers (deterministic offline fallback for dev/test) |
| Vector store | FAISS (local, per-user index)                                          |
| Database     | MongoDB                                                                  |
| Auth         | JWT (python-jose) + bcrypt                                                |
| Deployment   | Docker Compose (backend + frontend + MongoDB)                              |

## What's genuinely verified vs. what needs your API keys

This was built and tested in a sandboxed environment with **no network
access to OpenAI, Google, or the HuggingFace Hub**, and no live MongoDB
server. Rather than fake that, the code is built with real, swappable
provider interfaces:

| Component | What's real & tested here | What needs your keys/network |
|---|---|---|
| PDF/DOCX/TXT extraction | ✅ Real `pypdf`/`python-docx`, tested against a real generated PDF | — |
| Chunking + page citation tracking | ✅ Real, tested | — |
| FAISS vector store | ✅ Real index read/write/search, tested | — |
| Auth (JWT, bcrypt) | ✅ Real, tested | — |
| MongoDB persistence | ✅ Real `pymongo` code, tested against `mongomock` (no live Mongo in this sandbox) | Point `MONGODB_URI` at a real MongoDB instance |
| Embeddings | Interface + real `sentence-transformers` implementation written; tests use a deterministic offline stand-in | First run needs network to download the model from HuggingFace Hub |
| LLM answer generation | Interface + real OpenAI/Gemini implementations written; tests use a grounded template fallback | Set `OPENAI_API_KEY` or `GEMINI_API_KEY` for fluent, model-generated answers |

**In short:** the retrieval mechanics (the hard, easy-to-get-subtly-wrong
part of RAG) are proven end-to-end. The last mile — calling a real LLM and
downloading a real embedding model — just needs your credentials and
normal internet access, which this sandbox doesn't have.

## Project structure

```
StudyMate-AI/
├── backend/
│   ├── app.py                  # FastAPI entrypoint, all routers mounted
│   ├── config.py                # Settings (env-driven)
│   ├── exceptions.py            # Custom errors + centralized handlers
│   ├── requirements.txt         # Production deps
│   ├── requirements-dev.txt     # + testing deps
│   ├── .env.example
│   ├── schemas/                  # Request/response Pydantic models
│   ├── database/                 # Mongo client + document models
│   ├── rag/                      # loader, splitter, embeddings, retriever, generator, pipeline, study_tools
│   ├── routes/                   # auth, upload, chat, study_tools
│   ├── vectorstore/               # local FAISS index files (gitignored)
│   └── utils/                     # security, dependencies, file storage
├── frontend/
│   ├── src/
│   │   ├── pages/                 # Login, Register, Chat
│   │   ├── components/            # Sidebar, MessageBubble, FileUpload, SourceCitation, StudyToolsPanel
│   │   └── services/api.js         # single fetch wrapper
│   ├── Dockerfile, nginx.conf
│   └── package.json
├── documents/                       # uploaded files (gitignored)
├── tests/                            # 29 tests, backend
├── docker-compose.yml                 # backend + frontend + MongoDB
├── Dockerfile                          # backend image
└── README.md
```

## Local setup — backend

```bash
cd backend
python -m venv venv && source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt                  # includes prod deps + test tools
cp .env.example .env                                   # fill in real values, especially:
                                                          #   OPENAI_API_KEY or GEMINI_API_KEY
                                                          #   MONGODB_URI (a real MongoDB instance)
uvicorn app:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for interactive Swagger API docs
(auto-generated by FastAPI — every route, schema, and status code below is
also browsable there live).

## Local setup — frontend

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173, proxies /api to localhost:8000
```

## Running tests

```bash
cd StudyMate-AI            # project root
pip install -r backend/requirements-dev.txt
pytest tests/ -v
```

All 29 tests should pass without any API keys or a running MongoDB —
they run against mongomock and the deterministic/template offline providers.

## API reference

Every endpoint returns the same envelope:

```json
{ "success": true, "data": { "...": "..." }, "message": "optional" }
{ "success": false, "error": { "code": "NOT_FOUND", "message": "...", "details": null } }
```

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | — | Create account, returns JWT |
| POST | `/api/auth/login` | — | Returns JWT |
| GET | `/api/auth/me` | ✓ | Current user |
| POST | `/api/documents/` | ✓ | Upload + ingest a PDF/DOCX/TXT |
| GET | `/api/documents/` | ✓ | List your documents |
| GET | `/api/documents/{id}` | ✓ | Get one document |
| DELETE | `/api/documents/{id}` | ✓ | Delete a document |
| POST | `/api/chat/` | ✓ | Ask a question, get a cited answer |
| GET | `/api/chat/history` | ✓ | Past Q&A |
| POST | `/api/study-tools/summarize` | ✓ | Summarize selected documents |
| POST | `/api/study-tools/quiz` | ✓ | Generate quiz questions |
| POST | `/api/study-tools/flashcards` | ✓ | Generate flashcards |

## Deployment guide

### Docker Compose (simplest — runs everything together)

```bash
cp backend/.env.example backend/.env    # fill in real secrets first
docker compose up --build
```

- Frontend: `http://localhost`
- Backend: `http://localhost:8000`
- MongoDB: persisted in a named Docker volume (`mongo_data`)

### Render (backend)

1. New Web Service → connect your repo → root directory `backend/`
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
4. Add environment variables from `.env.example` (use a hosted MongoDB —
   e.g. MongoDB Atlas — for `MONGODB_URI`, since Render's filesystem isn't
   persistent across deploys for a self-hosted Mongo container)

### Vercel (frontend)

1. Import the repo, set root directory to `frontend/`
2. Framework preset: Vite
3. Add an environment-based rewrite (`vercel.json`) or set your backend's
   public URL and update `vite.config.js`'s proxy target for local dev —
   in production, point API calls at your deployed backend URL directly.

### AWS (either piece)

- Backend: containerize with the provided `Dockerfile`, deploy to ECS
  Fargate or Elastic Beanstalk; use MongoDB Atlas or DocumentDB for the
  database, and EFS (or S3 + a small refactor) for persistent
  `documents/` and `vectorstore/` storage across container restarts.
- Frontend: build with `npm run build`, serve the `dist/` folder from S3 +
  CloudFront.

### Production checklist

- [ ] Set a strong, random `JWT_SECRET_KEY` (never the `.env.example` default)
- [ ] Use a real, persistent MongoDB (Atlas recommended for zero ops)
- [ ] Set `OPENAI_API_KEY` or `GEMINI_API_KEY` for real LLM answers
- [ ] Move document ingestion off the request thread into a background
      worker (Celery/RQ) — currently synchronous for simplicity, which is
      fine for small PDFs but will time out on very large uploads
- [ ] Put `vectorstore/` and `documents/` on persistent, backed-up storage
- [ ] Set `DEBUG=false` and restrict CORS `allow_origins` to your real frontend domain
