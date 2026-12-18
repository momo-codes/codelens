# CodeLens AI

Choose **Add folder** in the local UI. Select a trusted Python project and confirm the browser prompt. Switch saved snapshots with the dropdown. **Refresh index** needs the same folder selected again. Only the folder name can be checked, so confirm the location for same-named folders.

The browser sends UTF-8 Python files to local FastAPI (500 files, 5 MB total). CodeLens stores top-level function text and vectors in .projects under random IDs. Methods are excluded. A refresh with no usable functions keeps the previous snapshot. The CLI still uses sample/. Keep the server local. Docker snapshots require a persistent volume at /app/.projects to survive container removal.

## Run locally

In this existing workspace, start Ollama and run the last two commands. For a fresh copy on Windows, install Python 3.14 and Ollama, open PowerShell in the project directory and run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python models.py
ollama pull qwen2.5-coder:1.5b
python semantic.py --build
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Open [CodeLens](http://127.0.0.1:8000) or [API docs](http://127.0.0.1:8000/docs). Choose a sample question and press Ctrl+Enter. Stop with Ctrl+C. Rebuild after changing sample files. Restart the server after changing Python modules or models. If port 8000 is already serving CodeLens, use the running instance.

## Architecture

```mermaid
flowchart LR
  A[Python files] --> B[AST functions]
  B --> C{Cached hash?}
  C -->|Yes| D[(JSON index)]
  C -->|No| E[MiniLM] --> D
  F[Browser] -->|POST /ask| G[FastAPI]
  G --> H[Embed question and rank by cosine]
  D --> H
  H -->|Below 0.20| I[Insufficient evidence]
  H -->|Best match| J[Local Qwen]
  J --> K[Answer plus indexed citation]
```

GET /stats counts indexed files, functions and dimensions. POST /ask accepts JSON such as `{"question":"How is the total price calculated?"}`. A valid but unsupported question can return a null source. Blank input returns 422. The UI shows end-to-end time including generation.

## Reproduce the experiment

```powershell
python -m unittest -v
python evaluate.py
python ask.py --show-context "How is the total price calculated?"
```

Four functions, twelve single-target queries and two unrelated queries. Full-query substring search scored 4/12 at rank one. Semantic search scored 11/12 at ranks one and two, and 12/12 at rank three. Both rejected both unrelated queries. “Reduce the purchase price” placed apply_discount third. Qwen sees only the first result. This measures retrieval, not answer accuracy.

In two local runs, median semantic lookup went from 820.04 ms to 143.81 ms after caching the tokenizer and ONNX session. The benchmark excludes index building and generation. Hardware, system load and warmup affect timings.

## Scope and deployment

The demo targets top-level Python functions in sample/. MiniLM uses up to 128 tokens per input. Rankings scan all vectors. A single inference lock limits concurrent work on a laptop. Keep this unauthenticated demo local. The JSON index contains source code. The cache version must change if the embedding pipeline changes.

Optional Docker Desktop build with Ollama running on the host and reachable via host.docker.internal. Use port 8001 to coexist with the native demo.

```powershell
docker build -t codelens .
docker run --rm -p 127.0.0.1:8001:8000 codelens
```

Open http://127.0.0.1:8001. The image contains a snapshot of sample/. Rebuild for edits. Docker deployment has not been tested here.

Keep `.projects/` and `index.json` local. Both can contain source code from indexed files and are excluded by `.gitignore`.
