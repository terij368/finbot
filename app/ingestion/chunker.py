"""Split page text into overlapping, source-traceable chunks."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    page_number: int
    chunk_index: int
    text: str


def chunk_pages(
    pages: list[tuple[int, str]],
    chunk_size: int,
    overlap: int,
) -> list[TextChunk]:
    """Split each page independently so every chunk retains its source page."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size")

    chunks: list[TextChunk] = []
    for page_number, text in pages:
        start = 0
        chunk_index = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            content = text[start:end].strip()
            if content:
                chunks.append(TextChunk(page_number, chunk_index, content))
                chunk_index += 1
            if end == len(text):
                break
            start = end - overlap
    return chunks
