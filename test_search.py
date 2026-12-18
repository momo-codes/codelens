import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from search import search


class SearchTests(unittest.TestCase):
    def test_source_types(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            expected = {"a.py", "b.js", "c.ts", "D.java"}
            for name in expected | {"notes.txt", "node_modules/vendor.js"}:
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_text("example", encoding="utf-8")
            self.assertEqual({hit[0] for hit in search("example", root)}, expected)

    def test_citation(self):
        self.assertEqual(search("total"), [("cart.py", 1, "def total(prices):")])

    def test_missing(self):
        self.assertEqual(search("cost"), [])

    def test_blank(self):
        self.assertEqual(search(" "), [])

    def test_nested_citation(self):
        self.assertEqual(search("apply_discount"), [
            ("checkout/cart.py", 1, "def apply_discount(amount, discount):")
        ])

    def test_uppercase(self):
        self.assertEqual(search("TOTAL"), [("cart.py", 1, "def total(prices):")])
