import sys
import json
import argparse
from functools import cache
from hashlib import sha256
from tempfile import NamedTemporaryFile
from time import perf_counter
from pathlib import Path
from chunks import functions
from search import SAMPLE, source_files
from embeddings import cosine_similarity

HERE = Path(__file__).resolve().parent
INDEX = HERE / "index.json"
MODEL = "Xenova/all-MiniLM-L6-v2/quantized-mean-v1"
sys.path.insert(0, str(HERE / ".deps"))
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer


@cache
def load_encoder():
    tokenizer = Tokenizer.from_file(str(HERE / "tokenizer.json"))
    session = ort.InferenceSession(str(HERE / "mini.onnx"), providers=["CPUExecutionProvider"])
    return tokenizer.compile(), session


def encode(texts):
    tokenizer, session = load_encoder()
    batch = tokenizer.encode_batch(texts)
    inputs = {
        "input_ids": np.array([t.ids for t in batch], dtype=np.int64),
        "attention_mask": np.array([t.attention_mask for t in batch], dtype=np.int64),
        "token_type_ids": np.array([t.type_ids for t in batch], dtype=np.int64),
    }
    tokens = session.run(None, {i.name: inputs[i.name] for i in session.get_inputs()})[0]
    # Average token vectors, leaving out padding added for batching.
    mask = inputs["attention_mask"][:, :, None]
    return ((tokens * mask).sum(axis=1) / mask.sum(axis=1)).tolist()


def fingerprint(code):
    return sha256(code.encode("utf-8")).hexdigest()


def build_index(root=SAMPLE, target=INDEX):
    # Refresh locations even when the function body has only moved.
    records = []
    for path in source_files(root):
        if path.suffix != ".py":
            continue
        try:
            for name, start, end, code in functions(path):
                records.append(dict(path=path.relative_to(root).as_posix(),
                                    name=name, start=start, end=end, code=code))
        except (SyntaxError, UnicodeError, OSError) as error:
            print(f"Skipping {path} ({error})", file=sys.stderr)
    save_records(records, target)


def save_records(records, target):
    started = perf_counter()
    cache = {}
    if target.exists():
        previous = json.loads(target.read_text(encoding="utf-8"))
        if previous["model"] == MODEL:
            cache = {fingerprint(r["code"]): r["vector"] for r in previous["records"]}
    missing = {}
    for record in records:
        key = fingerprint(record["code"])
        if key not in cache:
            missing[key] = record["code"]
    keys = list(missing)
    for offset in range(0, len(keys), 16):
        batch = keys[offset:offset + 16]
        vectors = encode([missing[key] for key in batch])
        cache.update(zip(batch, vectors, strict=True))
    for record in records:
        record["vector"] = cache[fingerprint(record["code"])]

    # Readers should see either the previous index or the complete new one.
    with NamedTemporaryFile("w", dir=target.parent, encoding="utf-8", delete=False) as out:
        json.dump({"model": MODEL, "records": records}, out)
    Path(out.name).replace(target)
    total = len(records)
    reused = total - len(missing)
    reuse_rate = 100 * reused / total if total else 0.0
    print(f"Indexed {total} functions in {perf_counter()-started:.3f}s. "
          f"Generated {len(missing)} vectors, reused {reused}. "
          f"Reuse rate: {reuse_rate:.2f}%")


def rank(question, target=INDEX):
    index = json.loads(target.read_text(encoding="utf-8"))
    if index["model"] != MODEL:
        raise ValueError("Model changed. Run python semantic.py --build")
    if not index["records"] or not question.strip():
        return []
    query = encode([question])[0]
    scores = [(cosine_similarity(query, r["vector"]), r) for r in index["records"]]
    return sorted(scores, key=lambda hit: hit[0], reverse=True)


def retrieve(question, minimum=0.20, k=2, target=INDEX):
    if target == INDEX and not INDEX.exists():
        build_index()
    return [hit for hit in rank(question, target) if hit[0] >= minimum][:k]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true", help="Refresh after editing sample files")
    parser.add_argument("words", nargs="*")
    args = parser.parse_args()
    if args.build or not INDEX.exists():
        build_index()
    if args.words or not args.build:
        results = retrieve(" ".join(args.words) or "Where is the cost calculated?")
        if not results:
            print("No matches")
        else:
            for i, (score, r) in enumerate(results, start=1):
                print(f"{i}: {score:.4f}  {r['path']}:{r['start']}-{r['end']} {r['name']}")
