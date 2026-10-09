"""Focused tests for text cleanup and source-aware chunking."""

import unittest

from app.ingestion.chunker import chunk_pages
from app.ingestion.cleaner import clean_text


class CleanerTests(unittest.TestCase):
    def test_normalizes_whitespace_and_removes_null_bytes(self) -> None:
        self.assertEqual(
            clean_text("  Revenue\t grew\x00\n\n\n  12% "),
            "Revenue grew\n\n 12%",
        )


class ChunkerTests(unittest.TestCase):
    def test_chunks_keep_page_numbers_and_overlap(self) -> None:
        chunks = chunk_pages([(3, "abcdefghij")], chunk_size=6, overlap=2)

        self.assertEqual([chunk.text for chunk in chunks], ["abcdef", "efghij"])
        self.assertEqual([chunk.page_number for chunk in chunks], [3, 3])
        self.assertEqual([chunk.chunk_index for chunk in chunks], [0, 1])

    def test_rejects_invalid_overlap(self) -> None:
        with self.assertRaises(ValueError):
            chunk_pages([(1, "text")], chunk_size=4, overlap=4)
