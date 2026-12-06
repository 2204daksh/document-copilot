# Document Copilot

An internal AI chatbot that lets analysts query a corpus of documents in plain English and get sourced, citable answers.

## The client

**Driftwood Capital** — fictional independent investment research firm. Their analysts spend half their week reading 10-Ks and 10-Qs before they can produce any original analysis. Document Copilot eats that intake work so they can skip straight to insight.

Full brief: [docs/client-brief.md](docs/client-brief.md)

## Stack

| Layer              | Choice                                               |
| ------------------ | ---------------------------------------------------- |
| Backend            | Python + FastAPI                                     |
| Frontend           | Vite + React SPA + TypeScript                        |
| Database           | Supabase Postgres (users, chats, documents, chunks)  |
| Migrations         | SQLAlchemy models + Alembic                          |
| Retrieval          | Supabase `pgvector` + Postgres full-text search      |
| Auth               | Supabase Auth (email only)                           |
| Hosting            | Railway                                              |
| LLM + embeddings   | OpenAI                                               |

## Repo layout

```text
document-copilot/
├── AGENTS.md           # agent instructions (read first)
├── README.md           # this file
├── data/               # local corpus + download script (payloads gitignored)
├── docs/
│   └── client-brief.md # the client one-pager
├── backend/            # FastAPI service
└── frontend/           # React SPA (Vite)
```

## Prerequisites

Install these before setting up `backend/` or `frontend/`:

| Tool | Version | Used for | Install |
| ---- | ------- | -------- | ------- |
| [Python](https://www.python.org/downloads/) | 3.12+ | Backend runtime | OS package manager or python.org |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | latest | Backend deps + `data/download.py` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| [Node.js](https://nodejs.org/) | 20+ (LTS) | Frontend toolchain | nodejs.org or `nvm install --lts` |
| [npm](https://docs.npmjs.com/downloading-and-installing-node-js-and-npm) | latest | Frontend package manager | Comes with Node.js |

You also need accounts/keys for external services once the app is wired up. Start with [docs/guides/supabase-setup.md](docs/guides/supabase-setup.md) (account + project), then create an [OpenAI API key](https://platform.openai.com/api-keys) when the LLM layer is wired up.

## Running locally

### 1. Backend

From `D:\AI\document-copilot\backend`:

```powershell
# Create .env from the example (fill in real values)
copy .env.example .env

# Install dependencies
uv sync

# Run migrations (Supabase direct connection, not the transaction pooler)
uv run alembic upgrade head

# Start the API
uv run uvicorn main:app --reload
```

The backend listens on **http://127.0.0.1:8000**. Try:

```
http://127.0.0.1:8000/health
```

Backend code lives under `backend/` (no `app/` wrapper):

```
backend/
├── core/            # config, context, exceptions
├── database/        # supabase.py (async client), connection.py (SQLAlchemy session manager)
├── domain/          # enums (MessageRole, ErrorCode)
├── dto/             # chat.py, error_response.py
├── models/          # SQLAlchemy models
├── repo/            # chat.py (Supabase data access)
├── routes/          # chat.py (FastAPI router)
├── service/         # chat.py (business logic)
├── main.py          # FastAPI entrypoint
└── pyproject.toml
```

Required `.env` variables (copy from `.env.example`):

```
SUPABASE_URL=...
SUPABASE_ANON_KEY=...
SUPABASE_SERVICE_ROLE_KEY=...
DATABASE_URL=postgresql+psycopg2://...   # direct session connection
LLM_API_KEY=...
LLM_EMBEDDING_MODEL=gemini-embedding-2
LLM_EMBEDDING_DIMENSIONS=1536
ALLOWED_ORIGINS=http://localhost:5173
```

### 2. Frontend

From `D:\AI\document-copilot\frontend`:

```powershell
# Install dependencies
npm install

# Create .env from the example (fill in real values)
copy .env.example .env

# Start the dev server
npm run dev

# Build (runs tsc -b && vite build)
npm run build
```

The frontend listens on **http://localhost:5173** (Vite default). Frontend packages are managed with npm (`package-lock.json` is committed).

Frontend code:

```
frontend/
├── src/
│   ├── lib/             # env.ts, supabase.ts, http.ts, api.ts, auth-context.ts, AuthProvider.tsx, utils.ts
│   ├── components/      # ui/ (shadcn primitives), ProtectedRoute.tsx
│   ├── pages/           # LoginPage.tsx, SignUpPage.tsx, HomePage.tsx
│   ├── App.tsx
│   └── main.tsx
├── index.html
├── vite.config.ts
└── package.json
```

Required `.env` variables (copy from `.env.example`):

```
VITE_API_BASE_URL=http://localhost:8000
VITE_SUPABASE_URL=https://your-project-ref.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-public-key
```

### 3. Full process

1. Install prerequisites (Python + uv, Node.js + npm).
2. Clone the repo and create `.env` files from `.env.example` in `backend/` and `frontend/` with your Supabase + API keys.
3. Start Supabase and note your project URL, anon key, service role key, and direct Postgres connection string (session connection, not the transaction pooler).
4. Backend: `uv sync`, `uv run alembic upgrade head`, `uv run uvicorn main:app --reload`.
5. Frontend: `npm install`, `npm run dev`.
6. Open http://localhost:5173, sign up / sign in with email, and chat.

## Sample SEC data

Use the standalone downloader to fetch a small local 10-K sample from SEC EDGAR.
Edit the params at the top of `data/download.py`, especially `USER_AGENT`, then run:

```bash
uv run data/download.py
```

By default this downloads the latest 5 10-K filings for AAPL, MSFT, NVDA, AMZN, and GOOGL into year folders under `data/downloads/` and writes a `manifest.json`.
Downloaded files are gitignored; the `data/` folder itself stays in git for the script and notes.
