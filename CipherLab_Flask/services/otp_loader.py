"""Loads the functions of the uploaded One-time-pad.ipynb *without modifying it*.

A notebook cannot be imported like a .py file, and its code cell also contains
an interactive ``while True`` menu at top level. This loader reads the notebook,
keeps ONLY the import statements and function definitions of each code cell
(unchanged source code) and executes them. The menu loop is skipped.
"""
import ast
import json
import os
import types

from utils.helpers import ALGORITHMS_DIR

NOTEBOOK = os.path.join(ALGORITHMS_DIR, "One-time-pad.ipynb")
_REQUIRED = ("generate_key", "encrypt", "decrypt", "find_key")


def load_otp(path=NOTEBOOK):
    with open(path, "r", encoding="utf-8") as f:
        nb = json.load(f)

    ns = {"__name__": "one_time_pad_notebook"}
    for cell in nb.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        source = "".join(cell.get("source", []))
        if not source.strip():
            continue
        tree = ast.parse(source, filename=path)
        keep = [n for n in tree.body
                if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))]
        module = ast.Module(body=keep, type_ignores=[])
        exec(compile(module, path, "exec"), ns)

    missing = [n for n in _REQUIRED if n not in ns]
    if missing:
        raise ImportError(f"One-time-pad.ipynb is missing functions: {missing}")
    return types.SimpleNamespace(**{n: ns[n] for n in _REQUIRED})
