# Financial PDF RAG

Upload financial PDF documents and ask questions grounded in their contents. The
FastAPI backend extracts text and page metadata, creates overlapping chunks,
stores them in SQLite, retrieves relevant passages with local BM25 text search,
and asks Groq to answer with page citations. Streamlit provides the upload and
question-answering interface.

## Requirements

- Python 3.10 or newer
- A Groq API key

The application does not include a PDF by default. Upload a document in the
Streamlit sidebar after starting both services.

## Setup

From the project root, create and activate the virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Set `GROQ_API_KEY` in `.env`. You can optionally set `GROQ_MODEL` to another
model available to your Groq account. Retrieval runs locally and does not
require an embedding API key. Keep API keys in `.env`, not `.env.example`.

## Run

Open two PowerShell terminals in the project root. These commands use the
project virtual environment directly, so activation is not required.

Terminal 1 — API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.api.main:app --reload
```

Terminal 2 — UI:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/ui.py
```

Open the Streamlit URL shown in the terminal (typically
`http://localhost:8501`). FastAPI documentation is available at
`http://localhost:8000/docs`.

## API

- `GET /health` — readiness check
- `GET /documents` — list indexed documents
- `POST /upload` — multipart PDF upload (maximum 20 MB)
- `POST /query` — ask a question, optionally scoped to a `document_id`

Example query body:

```json
{
  "question": "How did revenue change compared with the prior year?",
  "document_id": null,
  "top_k": 5
}
```

The API response includes the answer and retrieved passages with filename,
page number, and relevance score. Answers are instructed to cite the source
PDF pages and to say when the provided excerpts do not support a conclusion.
This is a document-search tool, not financial advice.

## Storage and evaluation

Uploaded source PDFs are written to `data/raw/`; document metadata and text
chunks are stored in `data/processed/financial_rag.sqlite3`. Both are
excluded from version control by default. Add document-specific test questions
and expected evidence to `evaluation/questions.json` as evaluation cases are
prepared.

Run the focused unit tests with:

```powershell
python -m unittest discover -s tests -v
```
