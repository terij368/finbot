"""Coordinate PDF parsing, text cleanup, chunking, and metadata."""

from app.config import CHUNK_OVERLAP, CHUNK_SIZE
from app.ingestion.chunker import TextChunk, chunk_pages
from app.ingestion.cleaner import clean_text
from app.ingestion.parser import extract_pdf_pages


def prepare_pdf(pdf_bytes: bytes) -> tuple[int, list[TextChunk]]:
    """Extract and prepare chunks, returning the page count and text chunks."""
    pages = extract_pdf_pages(pdf_bytes)
    cleaned_pages = [(page_number, clean_text(text)) for page_number, text in pages]
    chunks = chunk_pages(cleaned_pages, CHUNK_SIZE, CHUNK_OVERLAP)
    if not any(chunk.text for chunk in chunks):
        raise ValueError("No readable text was found in this PDF.")
    return len(pages), chunks
