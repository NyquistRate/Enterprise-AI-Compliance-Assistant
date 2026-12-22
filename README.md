# Enterprise AI Compliance & Risk Assistant

A portfolio-grade compliance decision-support prototype built with **FastAPI, Streamlit, LangGraph, Qdrant, Sentence Transformers, BM25 and cross-encoder reranking**.

> **Disclaimer:** Demonstration software only. It is not legal advice, a compliance certification, or a production-hardened system. Sample policies are fictional.

## Features
- Admin-only document upload: PDF, TXT and Markdown (up to 10 MB).
- Hybrid retrieval: Qdrant dense similarity + BM25, reciprocal rank fusion and cross-encoder reranking.
- LangGraph workflow: retrieve evidence, generate or extract an answer, validate citation IDs.
- Optional LLM support using Ollama or any compatible OpenAI chat API.
- JWT login with admin / analyst / viewer roles; SQLite audit trail.
- Streamlit interface, retrieval evaluation script, Docker Compose and GitHub Actions tests.

## Quick start — Windows 11

Install **Python 3.11**. Clone the repository, then from the project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py admin --role admin
```

Create a strong JWT secret for each backend session (retain the same secret while serving active sessions):

```powershell
$env:JWT_SECRET = (python -c "import secrets; print(secrets.token_hex(32))")
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In a **second** PowerShell terminal:

```powershell
.\.venv\Scripts\python.exe -m streamlit run ui.py
```

Open **http://localhost:8501**. Sign in as `admin`, upload `sample_data/access_policy.txt` and `sample_data/incident_policy.txt`, and ask: *What controls are required for privileged access?*

Windows shortcuts: `Setup_Windows.cmd` installs dependencies and creates an admin account, and `Start_Windows.cmd` launches the API/UI in extractive mode.

### Optional local LLM (Ollama)

Install [Ollama](https://ollama.com/), then run `ollama pull llama3.2:3b`. **Before launching the backend**, in its PowerShell terminal:

```powershell
$env:LLM_MODEL="llama3.2:3b"
$env:LLM_BASE_URL="http://localhost:11434/v1"
$env:OPENAI_API_KEY="ollama"
$env:JWT_SECRET=(python -c "import secrets; print(secrets.token_hex(32))")
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Without `LLM_MODEL`, answers are extractive and no paid API key is required. Cloud model providers receive retrieved document passages; do not send confidential documents without authorization.

## Architecture

```text
Streamlit -> FastAPI/JWT -> LangGraph
                            |-> Qdrant dense retrieval
                            |-> BM25 sparse retrieval
                            |-> Reciprocal Rank Fusion
                            |-> Cross-encoder reranker
                            |-> LLM answer (optional) -> citation-ID validation
SQLite: user accounts + audit events
```

## Main files

| Path | Responsibility |
|---|---|
| `app/main.py` | FastAPI endpoints, auth enforcement, upload and audit |
| `app/core.py` | Password hashing, JWT, text chunking, RRF |
| `app/retrieval.py` | Embeddings, Qdrant, BM25, reranker |
| `app/agent.py` | LangGraph question answering |
| `ui.py` | Streamlit dashboard |
| `manage.py` | Create accounts |
| `evaluate.py` | Retrieval hit rate and MRR |
| `tests/test_core.py` | Lightweight unit tests |

## Testing

```powershell
python -m pytest -v
python -m compileall app ui.py manage.py evaluate.py
```

After uploading sample data, run `python evaluate.py` with the API stopped if you are using embedded Qdrant (the database folder is locked while open). The demonstration dataset has only two labeled queries; no meaningful benchmark performance is claimed.

## Docker

Copy `.env.example` to `.env`, replace the default `JWT_SECRET` with a random secret and run:

```bash
docker compose up --build -d
docker compose exec api python manage.py admin --role admin
```

UI: http://localhost:8501. Docker Compose includes a standalone Qdrant service. With a separate Ollama host, configure network access and the relevant LLM environment variables.

## Security and limitations

- Single-organization demonstration: **no per-document ACLs or multi-tenant isolation**.
- Viewer accounts cannot run queries. Admins can upload and view audits.
- Citation validation checks **identifier syntax/range**, not actual entailment.
- Not built for public internet exposure: add TLS, secret management, rate limits, backups, malware scanning, monitoring, retention policies, and penetration testing before any real deployment.
- Reuploading a modified document may leave outdated chunks; BM25 scans all indexed text on every query.
- No OCR, reliable jurisdiction detection, automatic legal updates or autonomous multi-agent planning.
- First document indexing downloads embedding and reranking models.

## AWS deployment considerations

For a **private demo**, run Docker on an EC2 instance with adequate memory and storage, keep ports bound to loopback, and access over SSH forwarding. Public deployment requires additional application and infrastructure security controls. **No cloud infrastructure is provisioned in this repository.**

## License

No license has been selected yet. All rights reserved by the repository owner unless a license is added.
