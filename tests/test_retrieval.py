"""Focused tests for local text retrieval ordering."""

import unittest

from app.retrieval.search import rank_chunks


class RetrievalTests(unittest.TestCase):
    def test_rank_chunks_returns_best_text_match_first(self) -> None:
        chunks = [
            {"content": "Cost of goods sold and operating expenses."},
            {"content": "Revenue increased 12 percent compared to 2024."},
        ]

        ranked = rank_chunks(chunks, "revenue increased compared to 2024", top_k=1)

        self.assertIn("Revenue increased", ranked[0]["content"])
        self.assertGreater(ranked[0]["score"], 0)

    def test_rank_chunks_returns_no_results_for_punctuation_only_query(self) -> None:
        chunks = [{"content": "Revenue was 12 percent."}]

        self.assertEqual(rank_chunks(chunks, "???", top_k=5), [])
