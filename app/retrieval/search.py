"""Rank document chunks with BM25 text relevance scoring."""

import math
import re
from collections import Counter
from typing import Any


def _tokenize(text: str) -> list[str]:
    """Tokenize words and numeric strings while retaining decimal notation."""
    return re.findall(r"[a-z0-9]+(?:[.,%/-][a-z0-9]+)*", text.casefold())


def rank_chunks(
    chunks: list[dict[str, Any]],
    question: str,
    top_k: int,
) -> list[dict[str, Any]]:
    """Return chunks ranked by BM25 relevance to the question."""
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")
    if not chunks:
        return []

    tokenized_chunks = [_tokenize(chunk["content"]) for chunk in chunks]
    query_terms = _tokenize(question)
    if not query_terms:
        return []

    document_frequencies: Counter[str] = Counter()
    term_frequencies: list[Counter[str]] = []
    for terms in tokenized_chunks:
        frequencies = Counter(terms)
        term_frequencies.append(frequencies)
        document_frequencies.update(frequencies.keys())

    document_count = len(chunks)
    average_length = sum(map(len, tokenized_chunks)) / document_count or 1.0
    k1 = 1.5
    b = 0.75
    ranked = []
    for chunk, frequencies, terms in zip(
        chunks, term_frequencies, tokenized_chunks, strict=True
    ):
        length_normalizer = k1 * (1 - b + b * len(terms) / average_length)
        score = 0.0
        for term in query_terms:
            frequency = frequencies[term]
            if not frequency:
                continue
            document_frequency = document_frequencies[term]
            inverse_frequency = math.log(
                1
                + (document_count - document_frequency + 0.5)
                / (document_frequency + 0.5)
            )
            score += inverse_frequency * (
                frequency * (k1 + 1) / (frequency + length_normalizer)
            )
        ranked.append({**chunk, "score": score})

    return sorted(ranked, key=lambda chunk: chunk["score"], reverse=True)[:top_k]
