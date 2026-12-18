"""Small retrieval benchmark. Run from codelens with python evaluate.py."""
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from search import search
from semantic import build_index, rank

# Each answerable query has one expected function in this sample.
CASES = [
    ("total", "total"),
    ("item_count", "item_count"),
    ("average_price", "average_price"),
    ("apply_discount", "apply_discount"),
    ("Where is the cost calculated?", "total"),
    ("add up all prices", "total"),
    ("number of products", "item_count"),
    ("How many items are in the cart?", "item_count"),
    ("mean price", "average_price"),
    ("How is the average price calculated?", "average_price"),
    ("reduce the purchase price", "apply_discount"),
    ("subtract a discount", "apply_discount"),
    ("what is the weather today", None),
    ("verify a password", None),
]


def keyword(question, records):
    # Convert matching lines to unique functions in original search order.
    names = []
    for path, line, _ in search(question):
        for r in records:
            if r["path"] == path and r["start"] <= line <= r["end"]:
                if r["name"] not in names:
                    names.append(r["name"])
    return names


def measure(label, lookup):
    times = []
    hits1 = hits2 = hits3 = rejected = positives = 0
    print(f"\n{label} | expected -> returned (up to three)")
    for question, expected in CASES:
        start = perf_counter()
        names = lookup(question)[:3]
        times.append(1000 * (perf_counter() - start))
        if expected is None:
            rejected += not names
        else:
            positives += 1
            hits1 += expected in names[:1]
            hits2 += expected in names[:2]
            hits3 += expected in names
        print(f"{question}: {expected or '-'} -> {', '.join(names) or '-'}")
    print(f"Top 1: {hits1}/{positives} | Recall@2: {hits2}/{positives} | Recall@3: {hits3}/{positives} | "
          f"Unrelated rejected: {rejected}/{len(CASES)-positives} | "
          f"Median: {median(times):.2f} ms")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        index = Path(folder) / "benchmark.json"
        build_index(target=index)
        records = json.loads(index.read_text(encoding="utf-8"))["records"]
        names = [r["name"] for r in records]
        if len(names) != len(set(names)) or any(e and e not in names for _, e in CASES):
            raise ValueError("Check the sample function names and expected labels.")
        measure("Keyword", lambda q: keyword(q, records))
        measure("Semantic", lambda q: [r["name"] for score, r in rank(q, index)
                                       if score >= 0.20])
