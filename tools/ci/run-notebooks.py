#!/usr/bin/env python3
"""Execute every example notebook top to bottom on the synthetic fixtures (no key, no network).

    FINUTIES_MODE=fixtures python tools/ci/run-notebooks.py [notebook ...]

For each notebook: nbformat.validate, check that no outputs or execution counts are saved,
then run it with nbclient in its own folder. The executed copy is thrown away; nothing is
written back. Exit 1 if any notebook fails.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

ROOT = Path(__file__).resolve().parents[2]


def saved_outputs(nb) -> list[int]:
    return [i for i, c in enumerate(nb.cells)
            if c.cell_type == "code" and (c.get("outputs") or c.get("execution_count") is not None)]


def main(argv: list[str]) -> int:
    if os.environ.get("FINUTIES_MODE") != "fixtures":
        print("Set FINUTIES_MODE=fixtures: notebooks run on synthetic fixtures in CI, never on the live API.")
        return 2
    os.environ.setdefault("MPLBACKEND", "Agg")
    paths = [Path(p) for p in argv] or sorted((ROOT / "examples").rglob("*.ipynb"))
    paths = [p for p in paths if ".ipynb_checkpoints" not in p.parts]
    failed = 0
    for path in paths:
        rel = path.resolve().relative_to(ROOT)
        nb = nbformat.read(path, as_version=4)
        try:
            nbformat.validate(nb)
        except nbformat.ValidationError as err:
            print(f"FAIL {rel}: invalid nbformat ({err.message})")
            failed += 1
            continue
        if bad := saved_outputs(nb):
            print(f"FAIL {rel}: cells {bad} have saved outputs or execution counts")
            failed += 1
            continue
        started = time.monotonic()
        try:
            NotebookClient(nb, timeout=180, kernel_name="python3",
                           resources={"metadata": {"path": str(path.resolve().parent)}}).execute()
        except CellExecutionError as err:
            print(f"FAIL {rel}: {str(err).strip().splitlines()[-1] if str(err).strip() else err}")
            failed += 1
            continue
        cells = sum(1 for c in nb.cells if c.cell_type == "code")
        print(f"ok   {rel}: {cells} code cells in {time.monotonic() - started:.1f} s")
    print(f"notebooks: {len(paths) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
