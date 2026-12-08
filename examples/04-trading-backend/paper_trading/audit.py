"""Append-only JSON Lines audit log: one JSON object per line, one line per order event."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class AuditLog:
    def __init__(self, path: str | Path | None) -> None:
        """`path=None` keeps the events in memory only (handy for tests)."""
        self.path = Path(path) if path else None
        self.events: list[dict[str, Any]] = []
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, event: str, at: str, **fields: Any) -> dict[str, Any]:
        record = {"seq": len(self.events) + 1, "at": at, "event": event, **fields}
        self.events.append(record)
        if self.path:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, sort_keys=True) + "\n")
        return record


def read_audit(path: str | Path) -> list[dict[str, Any]]:
    with Path(path).open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]
