"""A tiny FinUties API client for the examples (Python 3.12, standard library only).

- The key comes from the environment variable FINUTIES_API_KEY (or a local .env file).
- The address comes from FINUTIES_API_BASE and defaults to https://data.finuties.com.
- Retries on rate limits (429, honouring Retry-After) and temporary server errors (502, 503, 504).
- Raises FinUtiesError with a plain message for every other error (401, 402, 403, 404, ...).
- FINUTIES_MODE=fixtures replays the synthetic responses in examples/_fixtures instead of calling
  the API: no key, no network. CI runs every notebook this way.

Usage:
    from finuties_client import FinUtiesClient, print_provenance
    client = FinUtiesClient()
    params = {"commodity": "WHEAT", "limit": 5}
    payload = client.get("/api/v1/cftc/legacy_futures-facts", params)
    print_provenance("GET", "/api/v1/cftc/legacy_futures-facts", payload, params)
    rows = client.rows(payload)
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping

DEFAULT_BASE = "https://data.finuties.com"
RETRY_STATUSES = frozenset({429, 502, 503, 504})
USER_AGENT = "finuties-examples/0.2 (+https://github.com/TechUties/FinUties)"
FIXTURES_DIR = Path(__file__).resolve().parents[2] / "_fixtures"
MODES = ("live", "fixtures")

HINTS = {
    400: "The request was not understood. Check the query parameters.",
    401: "The key is missing, wrong or expired. Copy a fresh key from your finuties.com settings.",
    402: "This route is not part of your plan. The examples only use routes a free account can read.",
    403: "Your key is not allowed to read this route.",
    404: "Route or item not found. Check the path for typos.",
    429: "Rate limit reached. Wait for the time in Retry-After and try again.",
}


class FinUtiesError(RuntimeError):
    """An API call failed. `status` is the HTTP status (0 for network errors or a missing key)."""

    def __init__(self, status: int, message: str, path: str = "", retry_after: float | None = None):
        super().__init__(f"HTTP {status} for {path}: {message}" if status else f"{path}: {message}")
        self.status = status
        self.path = path
        self.retry_after = retry_after


@dataclass
class Response:
    status: int
    headers: dict[str, str]
    body: bytes


# A transport takes (method, url, headers, timeout) and returns a Response.
# Tests pass a fake transport so they never touch the network.
Transport = Callable[[str, str, Mapping[str, str], float], Response]


def urllib_transport(method: str, url: str, headers: Mapping[str, str], timeout: float) -> Response:
    req = urllib.request.Request(url, method=method, headers=dict(headers))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (https by default)
            return Response(resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read())
    except urllib.error.HTTPError as exc:
        return Response(exc.code, {k.lower(): v for k, v in (exc.headers or {}).items()}, exc.read() or b"")


# -- fixtures (FINUTIES_MODE=fixtures) ------------------------------------------------------------

def fixture_name(path: str) -> str:
    """File name of the fixture for an API path: /api/v1/economics/eia-series -> api_v1_economics_eia_series.json, / -> root.json."""
    slug = re.sub(r"[^A-Za-z0-9]+", "_", path.strip("/")).strip("_")
    return f"{slug or 'root'}.json"


def _page(body: Any, params: Mapping[str, str]) -> Any:
    """Apply limit/offset to a fixture list the way the API does, and set total/limit/offset."""
    try:
        limit = int(params["limit"]) if "limit" in params else None
        offset = int(params.get("offset", 0))
    except ValueError:
        return body
    if isinstance(body, list):
        return body[offset:offset + limit] if limit is not None else body[offset:]
    if isinstance(body, dict) and isinstance(body.get("items"), list):
        items = body["items"]
        out = dict(body)
        out["items"] = items[offset:offset + limit] if limit is not None else items[offset:]
        out["total"] = len(items)
        out["offset"] = offset
        if limit is not None:
            out["limit"] = limit
        return out
    return body


def fixture_transport(directory: Path | str | None = None) -> Transport:
    """A transport that answers from examples/_fixtures/*.json (synthetic data, no network).

    A fixture file holds {"synthetic": true, "responses": [{"match": {...}, "status": 200, "body": ...}]}.
    The first response whose `match` items all equal the query parameters wins; a response
    without `match` is the default.
    """
    folder = Path(directory or os.environ.get("FINUTIES_FIXTURES_DIR") or FIXTURES_DIR)

    def transport(method: str, url: str, headers: Mapping[str, str], timeout: float) -> Response:
        parts = urllib.parse.urlsplit(url)
        params = dict(urllib.parse.parse_qsl(parts.query))
        file = folder / fixture_name(parts.path)
        if not file.is_file():
            body = {"detail": f"no fixture for {parts.path} ({file.name}); add one to examples/_fixtures"}
            return Response(404, {}, json.dumps(body).encode())
        fixture = json.loads(file.read_text("utf-8"))
        if fixture.get("synthetic") is not True:
            raise ValueError(f"{file.name}: fixtures must carry \"synthetic\": true")
        for option in fixture.get("responses", []):
            match = option.get("match") or {}
            if all(str(params.get(k)) == str(v) for k, v in match.items()):
                status = int(option.get("status", 200))
                body = _page(option.get("body"), params) if status == 200 else option.get("body")
                hdrs = {"x-finuties-fixture": file.name, **{k.lower(): v for k, v in option.get("headers", {}).items()}}
                return Response(status, hdrs, json.dumps(body).encode())
        return Response(404, {}, json.dumps({"detail": f"{file.name} has no response for {params}"}).encode())

    return transport


# -- .env --------------------------------------------------------------------------------------

def load_dotenv(start: Path | None = None) -> None:
    """Read KEY=VALUE lines from the nearest .env (walking up from `start`) into os.environ.

    Variables that are already set win. Only for local convenience; never commit .env files.
    """
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        for env in (folder / ".env", folder / "examples" / ".env"):
            if env.is_file():
                for line in env.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, _, value = line.partition("=")
                    os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
                return


# -- client ------------------------------------------------------------------------------------

@dataclass
class FinUtiesClient:
    api_key: str | None = None
    base_url: str | None = None
    mode: str | None = None
    timeout: float = 30.0
    max_retries: int = 3
    backoff_seconds: float = 1.0
    max_retry_wait: float = 60.0
    transport: Transport | None = None
    sleep: Callable[[float], None] = time.sleep
    last_headers: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.api_key is None or self.base_url is None or self.mode is None:
            load_dotenv()
        if self.api_key is None:
            self.api_key = os.environ.get("FINUTIES_API_KEY", "")
        self.api_key = self.api_key.strip()
        self.base_url = (self.base_url or os.environ.get("FINUTIES_API_BASE") or DEFAULT_BASE).rstrip("/")
        if not self.base_url.startswith(("https://", "http://localhost", "http://127.0.0.1")):
            raise ValueError("FINUTIES_API_BASE must start with https:// (plain http only for localhost)")
        self.mode = (self.mode or os.environ.get("FINUTIES_MODE") or "live").strip().lower()
        if self.mode not in MODES:
            raise ValueError(f"FINUTIES_MODE must be one of {MODES}, got {self.mode!r}")
        if self.transport is None:
            self.transport = fixture_transport() if self.mode == "fixtures" else urllib_transport

    @property
    def fixtures(self) -> bool:
        """True when answers come from the synthetic fixtures, not the API."""
        return self.mode == "fixtures"

    @property
    def has_key(self) -> bool:
        """True when routes that need a key can be called (a key is set, or fixtures replay them)."""
        return bool(self.api_key) or self.fixtures

    # -- requests -------------------------------------------------------------------------
    def get(self, path: str, params: Mapping[str, Any] | None = None, *, auth: bool = True) -> Any:
        """GET a route and return the decoded JSON. `auth=False` for routes that need no key."""
        if auth and not self.has_key:
            raise FinUtiesError(0, "FINUTIES_API_KEY is not set. Create a free account at "
                                   "https://www.finuties.com and copy your key from Settings.", path)
        if not path.startswith("/"):
            raise ValueError("path must start with '/'")
        query = urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v is not None})
        url = f"{self.base_url}{path}" + (f"?{query}" if query else "")
        headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
        if auth and self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        attempt = 0
        while True:
            try:
                resp = self.transport("GET", url, headers, self.timeout)
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                if attempt >= self.max_retries:
                    raise FinUtiesError(0, f"network error: {exc}", path) from exc
                self.sleep(self.backoff_seconds * 2**attempt)
                attempt += 1
                continue
            self.last_headers = resp.headers
            if 200 <= resp.status < 300:
                return json.loads(resp.body or b"null")
            retry_after = _retry_after(resp.headers)
            if resp.status in RETRY_STATUSES and attempt < self.max_retries:
                wait = retry_after if retry_after is not None else self.backoff_seconds * 2**attempt
                if wait > self.max_retry_wait:
                    raise FinUtiesError(resp.status, f"{_error_message(resp)} The API asks to wait {wait:.0f} s, "
                                        f"longer than this example waits ({self.max_retry_wait:.0f} s).",
                                        path, retry_after)
                self.sleep(wait)
                attempt += 1
                continue
            raise FinUtiesError(resp.status, _error_message(resp), path, retry_after)

    def iter_pages(self, path: str, params: Mapping[str, Any] | None = None, *,
                   page_size: int = 200, max_pages: int = 5) -> Iterator[list[dict[str, Any]]]:
        """Yield pages of rows using limit/offset. Stops at a short page or after `max_pages`."""
        params = dict(params or {})
        for page in range(max_pages):
            payload = self.get(path, {**params, "limit": page_size, "offset": page * page_size})
            rows = self.rows(payload)
            yield rows
            if len(rows) < page_size:
                return

    @staticmethod
    def rows(payload: Any) -> list[dict[str, Any]]:
        """Return the list of rows from a response ({items: [...]}, {data: [...]}, or a bare list).

        Rows that carry their fields in a nested `payload` object are flattened.
        """
        if isinstance(payload, list):
            items = payload
        elif isinstance(payload, dict):
            items = next((payload[k] for k in ("items", "data", "rows", "results")
                          if isinstance(payload.get(k), list)), [])
        else:
            items = []
        out = []
        for row in items:
            if isinstance(row, dict) and isinstance(row.get("payload"), dict):
                row = {**row["payload"], **{k: v for k, v in row.items() if k != "payload"}}
            out.append(row)
        return out

    def rate_limit(self) -> dict[str, str]:
        """Rate-limit headers of the last response (X-RateLimit-*, Retry-After), if any."""
        return {k: v for k, v in self.last_headers.items()
                if k.startswith("x-ratelimit-") or k == "retry-after"}


# -- provenance --------------------------------------------------------------------------------

LIST_KEYS = ("items", "data", "rows", "results", "recipes", "entries", "instruments", "markets", "domains")


def _count(payload: Any) -> tuple[int | None, int | None]:
    """(rows returned, total the API reports) or (None, None) for a single object."""
    if isinstance(payload, list):
        return len(payload), None
    if not isinstance(payload, dict):
        return None, None
    total = payload.get("total") if isinstance(payload.get("total"), int) else None
    for holder in (payload, payload.get("data")):
        if isinstance(holder, dict):
            for key in LIST_KEYS:
                value = holder.get(key)
                if isinstance(value, list) or (key == "domains" and isinstance(value, dict)):
                    return len(value), total
    return None, None


def provenance(method: str, path: str, payload: Any, params: Mapping[str, Any] | None = None,
               *, mode: str | None = None) -> str:
    """One line that lets anyone rerun the query.

    method, path and parameters, pull time (UTC), the as_of the response states, the row count
    ("empty" when nothing came back, "partial" when the API holds more rows than were returned)
    and the source the response names.
    """
    q = ("?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})) if params else ""
    pulled = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    parts = [f"{method} {path}{q}", f"pulled_at={pulled}"]
    if isinstance(payload, dict):
        for key in ("as_of", "generated_at", "updated_at"):
            if payload.get(key):
                parts.append(f"{key}={payload[key]}")
                break
    n, total = _count(payload)
    offset = int(params.get("offset", 0)) if params and str(params.get("offset", "0")).isdigit() else 0
    if n is None:
        parts.append("rows=object")
    elif n == 0:
        parts.append("rows=empty")
    elif total is not None and total > offset + n:
        parts.append(f"rows={n} of {total} (partial: page with offset for more)")
    else:
        parts.append(f"rows={n}")
    mode = mode or os.environ.get("FINUTIES_MODE", "live")
    source = None
    if isinstance(payload, dict):
        source = next((str(payload[k]) for k in ("source", "source_family", "provider")
                       if isinstance(payload.get(k), str) and payload.get(k)), None)
    if mode == "fixtures" or (isinstance(payload, dict) and payload.get("synthetic") is True):
        source = "synthetic fixture (FINUTIES_MODE=fixtures), not real data"
    parts.append(f"source={source or 'FinUties API'}")
    return " ".join(parts)


def print_provenance(method: str, path: str, payload: Any, params: Mapping[str, Any] | None = None,
                     *, mode: str | None = None) -> None:
    """Print the provenance line (see `provenance`)."""
    print("provenance:", provenance(method, path, payload, params, mode=mode))


# -- helpers -----------------------------------------------------------------------------------

def _retry_after(headers: Mapping[str, str]) -> float | None:
    value = headers.get("retry-after")
    try:
        return max(0.0, float(value)) if value is not None else None
    except ValueError:
        return None


def _error_message(resp: Response) -> str:
    detail = ""
    try:
        body = json.loads(resp.body or b"{}")
        if isinstance(body, dict):
            raw = body.get("detail") or body.get("error") or body.get("message") or ""
            if isinstance(raw, dict):
                raw = raw.get("message") or raw.get("code") or ""
            detail = str(raw)
    except (ValueError, UnicodeDecodeError):
        detail = resp.body[:200].decode("utf-8", "replace")
    hint = HINTS.get(resp.status, "Temporary problem on the server. Try again later." if resp.status >= 500 else "")
    return " ".join(p for p in (detail, hint) if p) or "request failed"


def run_cli(main: Callable[..., int], *args: Any) -> int:
    """Run an example's main() and turn a FinUtiesError into one readable line and exit code 1."""
    try:
        return main(*args)
    except FinUtiesError as err:
        print(f"error: {err}")
        return 1
