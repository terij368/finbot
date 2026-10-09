"""Persist uploaded PDFs and their text chunks in SQLite."""

import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import DATABASE_PATH, RAW_DATA_PATH


def _connect() -> sqlite3.Connection:
    """Open a connection after ensuring the local data directories exist."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_DATA_PATH.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_store() -> None:
    """Create the document and chunk tables if this is the first run."""
    with _connect() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                content_hash TEXT NOT NULL,
                page_count INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                page_number INTEGER NOT NULL,
                chunk_index INTEGER NOT NULL,
                content TEXT NOT NULL,
                -- Retained so databases created by the earlier embedding version remain writable.
                embedding TEXT NOT NULL DEFAULT '[]'
            );
            CREATE INDEX IF NOT EXISTS chunks_document_id_idx
                ON chunks(document_id);
            """
        )


def add_document(
    filename: str,
    pdf_bytes: bytes,
    content_hash: str,
    page_count: int,
    chunks: list[dict[str, Any]],
) -> dict[str, Any]:
    """Persist one uploaded PDF and all its prepared text chunks."""
    document_id = str(uuid.uuid4())
    uploaded_at = datetime.now(timezone.utc).isoformat()
    safe_filename = Path(filename).name
    destination = RAW_DATA_PATH / f"{document_id}.pdf"

    with _connect() as connection:
        connection.execute(
            """
            INSERT INTO documents (id, filename, content_hash, page_count, uploaded_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (document_id, safe_filename, content_hash, page_count, uploaded_at),
        )
        connection.executemany(
            """
            INSERT INTO chunks
                (document_id, page_number, chunk_index, content, embedding)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (
                    document_id,
                    chunk["page_number"],
                    chunk["chunk_index"],
                    chunk["text"],
                    "[]",
                )
                for chunk in chunks
            ],
        )
    destination.write_bytes(pdf_bytes)
    return {
        "id": document_id,
        "filename": safe_filename,
        "page_count": page_count,
        "uploaded_at": uploaded_at,
        "chunk_count": len(chunks),
    }


def list_documents() -> list[dict[str, Any]]:
    """List uploaded PDFs, newest first."""
    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT d.id, d.filename, d.page_count, d.uploaded_at,
                   COUNT(c.id) AS chunk_count
            FROM documents AS d
            LEFT JOIN chunks AS c ON c.document_id = d.id
            GROUP BY d.id
            ORDER BY d.uploaded_at DESC
            """
        ).fetchall()
    return [dict(row) for row in rows]


def get_chunks(document_id: str | None = None) -> list[dict[str, Any]]:
    """Load stored text chunks, optionally for one document."""
    query = """
        SELECT c.document_id, d.filename, c.page_number, c.chunk_index, c.content
        FROM chunks AS c
        JOIN documents AS d ON d.id = c.document_id
    """
    parameters: tuple[str, ...] = ()
    if document_id:
        query += " WHERE c.document_id = ?"
        parameters = (document_id,)
    with _connect() as connection:
        rows = connection.execute(query, parameters).fetchall()
    return [
        {
            "document_id": row["document_id"],
            "filename": row["filename"],
            "page_number": row["page_number"],
            "chunk_index": row["chunk_index"],
            "content": row["content"],
        }
        for row in rows
    ]
