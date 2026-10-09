"""Extract page-aware text from PDF documents."""

from io import BytesIO

from pypdf import PdfReader


def extract_pdf_pages(pdf_bytes: bytes) -> list[tuple[int, str]]:
    """Return each PDF page's one-based page number and extracted text."""
    reader = PdfReader(BytesIO(pdf_bytes))
    return [
        (page_number, page.extract_text() or "")
        for page_number, page in enumerate(reader.pages, start=1)
    ]
