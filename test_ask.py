import unittest
from unittest.mock import patch
import ask


class AnswerTests(unittest.TestCase):
    @patch("ask.generate")
    @patch("semantic.rank")
    def test_weak_hit_skips_generation(self, rank, generate):
        rank.return_value = [(0.19, {})]
        self.assertEqual(ask.answer("weather"), ask.UNKNOWN)
        generate.assert_not_called()

    @patch("ask.generate")
    @patch("semantic.rank")
    def test_source_and_abstention(self, rank, generate):
        rank.return_value = [(0.20, dict(path="a/b.py", start=3, end=4,
                                         name="one", code="def one(): return 1"))]
        generate.return_value = "Returns 1."
        self.assertIn("a/b.py:3-4", ask.answer("one"))
        generate.return_value = "UNKNOWN"
        self.assertEqual(ask.answer("why?"), ask.UNKNOWN)
