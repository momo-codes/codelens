from pathlib import Path
import sys
import os

SAMPLE = Path(__file__).parent / "sample"

SUPPORTED_EXTENSIONS = {".py", ".js", ".ts", ".java"}


def source_files(root):
   
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in {".deps", ".git", ".venv", "venv", "__pycache__", "node_modules"})
        for name in sorted(files):
            path = Path(folder) / name
            if path.suffix in SUPPORTED_EXTENSIONS and not path.is_symlink():
                yield path


def search(query, root=SAMPLE):
    if not query.strip():
        return []
    matches = []
    query = query.lower()
    for path in source_files(root):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (UnicodeError, OSError) as error:
            print(f"Skipping {path} ({error})", file=sys.stderr)
            continue
        for number, line in enumerate(lines, start=1):
            if query in line.lower():
                matches.append((path.relative_to(root).as_posix(), number, line))
    return matches


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit('Usage: python search.py "search text" [folder]')
    root = Path(sys.argv[2]) if len(sys.argv) == 3 else SAMPLE
    if not root.is_dir():
        sys.exit("Choose an existing folder")
    results = search(sys.argv[1], root)
    for name, number, line in results:
        print(f"{name}:{number}  {line}")
    if not results:
        print("No matches")
