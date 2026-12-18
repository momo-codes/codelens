"""Show top-level Python functions with their source locations."""
import ast
from search import SAMPLE, source_files


def functions(path):
    source = path.read_text(encoding="utf-8")
    yield from parse_functions(source, str(path))


def parse_functions(source, filename):
    tree = ast.parse(source, filename=filename)
    lines = source.splitlines()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            end = node.end_lineno
            code = "\n".join(lines[start - 1:end])
            yield node.name, start, end, code


if __name__ == "__main__":
    for path in source_files(SAMPLE):
        if(path.suffix != ".py"):
            continue
        relpath = path.relative_to(SAMPLE).as_posix()
        for name, start, end, code in functions(path):
            print(f"{relpath}:{start}-{end}  {name}")
            print(code)
            print()
