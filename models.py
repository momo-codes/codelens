"""Fetch and verify the embedding assets for a fresh checkout."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

BASE = "https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/main/"
FILES = [
    ("mini.onnx", "onnx/model_quantized.onnx", "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1"),
    ("tokenizer.json", "tokenizer.json", "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0"),
]

if __name__ == "__main__":
    for name, remote, digest in FILES:
        path = Path(__file__).with_name(name)
        if path.exists():
            content = path.read_bytes()
        else:
            with urlopen(BASE + remote, timeout=120) as response:
                content = response.read()
        if sha256(content).hexdigest() != digest:
            raise SystemExit(f"Checksum mismatch for {name}. Check the model version.")
        if not path.exists():
            path.write_bytes(content)
        print("Verified", name)
