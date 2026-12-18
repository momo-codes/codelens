from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

from ask import explain
from semantic import INDEX, save_records
from chunks import parse_functions
from uuid import uuid4
import re
import json

app = FastAPI(title="CodeLens")
inference = Lock()
STORE = INDEX.parent / ".projects"


def index_for(project):
    if project == "sample":
        return INDEX
    if re.fullmatch("[a-f0-9]{32}", project):
        target = STORE / project / "index.json"
        if target.is_file():
            return target
    raise HTTPException(404, "Project not found.")


class Folder(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    files: dict[str, str] = Field(min_length=1, max_length=500)


@app.get("/projects")
def projects():
    items = [{"id": "sample", "name": "Sample"}]
    for file in sorted(STORE.glob("*/name.txt")):
        if (file.parent / "index.json").exists():
            items.append({"id": file.parent.name, "name": file.read_text(encoding="utf-8")})
    return items


@app.post("/projects")
def import_folder(folder: Folder, project: str | None = None):
    if project == "sample":
        raise HTTPException(400, "The sample is reserved.")
    if sum(len(text.encode()) for text in folder.files.values()) > 5_000_000:
        raise HTTPException(413, "Choose a smaller folder (5 MB maximum).")
    records, skipped = [], []
    for path, text in folder.files.items():
        if not path.endswith(".py") or ".." in path.split("/") or path.startswith("/") or "\\" in path:
            raise HTTPException(400, "Expected relative Python file names.")
        try:
            for name, start, end, code in parse_functions(text, path):
                records.append(dict(path=path, name=name, start=start, end=end, code=code))
        except (SyntaxError, ValueError, RecursionError):
            skipped.append(path)
    if not records:
        raise HTTPException(422, "No readable top-level Python functions found. Existing indexes are unchanged.")
    with inference:
        if project is None:
            project = uuid4().hex
            target = STORE / project / "index.json"
            target.parent.mkdir(parents=True)
            (target.parent / "name.txt").write_text(folder.name, encoding="utf-8")
        else:
            target = index_for(project)
            if (target.parent / "name.txt").read_text(encoding="utf-8") != folder.name:
                raise HTTPException(400, "Select the original folder to refresh this project.")
        save_records(records, target)
    return {"id": project, "skipped": skipped}


class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=500)


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.post("/ask")
def ask(body: Question, project: str = "sample"):
    # Keep just one model request active on this laptop.
    with inference:
        try:
            return explain(body.question, target=index_for(project))
        except OSError as error:
            raise HTTPException(503, "Check that Ollama is running and the model is installed.") from error
        except (ValueError, KeyError) as error:
            raise HTTPException(500, "Check the index and model response.") from error


@app.get("/stats")
def stats(project: str = "sample"):
    target = index_for(project)
    if not target.exists():
        raise HTTPException(404, "Run python semantic.py --build to create the index.")
    data = json.loads(target.read_text(encoding="utf-8"))
    records = data["records"]
    return {
        "total_functions": len(records),
        "total_files": len(set(record["path"] for record in records)),
        "embedding_dimensions": len(records[0]["vector"]) if records else 0,
    }
