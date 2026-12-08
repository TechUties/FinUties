"""Make the example folders importable. Tests run offline: no key, no network."""
import socket
import sys
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
for sub in ("_shared/python", "02-statistics", "03-mathematics", "04-trading-backend"):
    sys.path.insert(0, str(EXAMPLES / sub))


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Fail loudly if a test tries to open a network connection."""
    def guard(*args, **kwargs):
        raise RuntimeError("offline tests must not open network connections")
    monkeypatch.setattr(socket, "create_connection", guard)
    monkeypatch.setattr(socket.socket, "connect", guard)
