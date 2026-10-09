"""FastAPI service for PDF ingestion and grounded document questions."""

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from groq import GroqError
from pydantic import BaseModel, Field

from app.config import MAX_UPLOAD_BYTES
from app.generation.answer import generate_answer
from app.ingestion.metadata import content_hash
from app.ingestion.pipeline import prepare_pdf
from app.retrieval.search import rank_chunks
from app.retrieval.store import add_document, get_chunks, initialize_store, list_documents


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize persistent storage before serving requests."""
    initialize_store()
    yield


app = FastAPI(
    title="Financial Document RAG API",
    description="Upload financial PDFs and ask questions grounded in their content.",
    version="1.0.0",
    lifespan=lifespan,
)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    document_id: str | None = None
    top_k: int = Field(default=5, ge=1, le=10)


@app.get("/health")
def health() -> dict[str, str]:
    """Expose a small readiness check for the frontend."""
    return {"status": "ok"}


@app.get("/documents")
def documents() -> list[dict[str, Any]]:
    """Return all uploaded documents."""
    return list_documents()


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)) -> dict[str, Any]:
    """Validate, parse, and persist one uploaded PDF."""
    filename = file.filename or "uploaded.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")
    pdf_bytes = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(pdf_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="PDF exceeds the 20 MB upload limit.")
    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")

    try:
        page_count, chunks = prepare_pdf(pdf_bytes)
        stored_chunks = [
            {
                "page_number": chunk.page_number,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
            }
            for chunk in chunks
        ]
        return add_document(
            filename,
            pdf_bytes,
            content_hash(pdf_bytes),
            page_count,
            stored_chunks,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.post("/query")
def query_document(request: QuestionRequest) -> dict[str, Any]:
    """Retrieve relevant excerpts and generate a cited answer."""
    stored_chunks = get_chunks(request.document_id)
    if not stored_chunks:
        raise HTTPException(
            status_code=404,
            detail="No indexed PDF content was found. Upload a PDF and try again.",
        )
    try:
        sources = rank_chunks(stored_chunks, request.question, request.top_k)
        if not sources or sources[0]["score"] == 0:
            return {
                "answer": "I couldn't find relevant passages for that question in the selected documents.",
                "sources": [],
            }
        answer = generate_answer(request.question, sources)
    except (GroqError, RuntimeError, ValueError) as error:
        raise HTTPException(status_code=502, detail=str(error)) from error

    return {
        "answer": answer,
        "sources": [
            {
                "filename": source["filename"],
                "page_number": source["page_number"],
                "content": source["content"],
                "score": round(source["score"], 4),
            }
            for source in sources
        ],
    }
