import json

import pytest

from finuties_client import FinUtiesClient, FinUtiesError, Response, provenance


class FakeTransport:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, method, url, headers, timeout):
        self.calls.append((method, url, dict(headers)))
        status, body, headers_out = self.responses.pop(0)
        return Response(status, headers_out, json.dumps(body).encode())


def client(responses, **kw):
    t = FakeTransport(responses)
    c = FinUtiesClient(api_key="test-key", base_url="https://api.example.test", mode="live", transport=t,
                       sleep=lambda s: t.calls.append(("sleep", s, {})), **kw)
    return c, t


def test_key_and_base_from_environment(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FINUTIES_API_KEY", "env-key")
    monkeypatch.delenv("FINUTIES_API_BASE", raising=False)
    c = FinUtiesClient(transport=FakeTransport([]))
    assert c.api_key == "env-key"
    assert c.base_url == "https://data.finuties.com"


def test_dotenv_is_read_when_env_missing(monkeypatch, tmp_path):
    (tmp_path / ".env").write_text("FINUTIES_API_KEY=from-file\nFINUTIES_API_BASE=https://other.example.test/\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("FINUTIES_API_KEY", raising=False)
    monkeypatch.delenv("FINUTIES_API_BASE", raising=False)
    c = FinUtiesClient(transport=FakeTransport([]))
    assert (c.api_key, c.base_url) == ("from-file", "https://other.example.test")


def test_plain_http_refused_except_localhost():
    with pytest.raises(ValueError):
        FinUtiesClient(api_key="k", base_url="http://api.example.test")
    FinUtiesClient(api_key="k", base_url="http://localhost:8000")


def test_missing_key_fails_before_any_request(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("FINUTIES_API_KEY", raising=False)
    monkeypatch.delenv("FINUTIES_MODE", raising=False)  # CI runs the tests with FINUTIES_MODE=fixtures
    t = FakeTransport([])
    c = FinUtiesClient(base_url="https://api.example.test", transport=t)
    with pytest.raises(FinUtiesError, match="FINUTIES_API_KEY is not set"):
        c.get("/api/v1/auth/me")
    assert t.calls == []


def test_bearer_header_and_query():
    c, t = client([(200, {"items": [{"a": 1}]}, {})])
    payload = c.get("/api/v1/x/y", {"limit": 5, "skip": None})
    method, url, headers = t.calls[0]
    assert url == "https://api.example.test/api/v1/x/y?limit=5"
    assert headers["Authorization"] == "Bearer test-key"
    assert c.rows(payload) == [{"a": 1}]


def test_public_route_sends_no_key():
    c, t = client([(200, {"status": "online"}, {})])
    c.get("/health", auth=False)
    assert "Authorization" not in t.calls[0][2]


def test_retries_429_with_retry_after_then_succeeds():
    c, t = client([(429, {"detail": "slow down"}, {"retry-after": "2"}), (200, {"items": []}, {})])
    assert c.get("/api/v1/x/y") == {"items": []}
    assert ("sleep", 2.0, {}) in t.calls


def test_retries_5xx_with_backoff_then_gives_up():
    c, t = client([(503, {}, {})] * 4, backoff_seconds=0.5)
    with pytest.raises(FinUtiesError) as err:
        c.get("/api/v1/x/y")
    assert err.value.status == 503
    assert [s for kind, s, _ in t.calls if kind == "sleep"] == [0.5, 1.0, 2.0]


@pytest.mark.parametrize("status,hint", [(401, "missing, wrong or expired"), (402, "not part of your plan"),
                                         (404, "not found")])
def test_client_errors_are_not_retried_and_explained(status, hint):
    c, t = client([(status, {"detail": "nope"}, {})])
    with pytest.raises(FinUtiesError, match=hint) as err:
        c.get("/api/v1/x/y")
    assert err.value.status == status
    assert len(t.calls) == 1


def test_iter_pages_stops_on_short_page():
    page = lambda n: (200, {"items": [{"i": i} for i in range(n)]}, {})  # noqa: E731
    c, t = client([page(2), page(2), page(1)])
    pages = list(c.iter_pages("/api/v1/x/y", page_size=2, max_pages=10))
    assert [len(p) for p in pages] == [2, 2, 1]
    assert t.calls[1][1].endswith("limit=2&offset=2")


def test_iter_pages_respects_max_pages():
    c, _ = client([(200, {"items": [{}, {}]}, {})] * 3)
    assert len(list(c.iter_pages("/api/v1/x/y", page_size=2, max_pages=3))) == 3


def test_rows_shapes_and_payload_flattening():
    assert FinUtiesClient.rows([{"a": 1}]) == [{"a": 1}]
    assert FinUtiesClient.rows({"data": [{"a": 1}]}) == [{"a": 1}]
    assert FinUtiesClient.rows({"items": [{"date": "2026-01-02", "payload": {"close": 5}}]}) == [{"close": 5, "date": "2026-01-02"}]
    assert FinUtiesClient.rows({"nothing": 1}) == []


def test_rate_limit_headers_and_provenance():
    c, _ = client([(200, {"items": [{}], "as_of": "2026-01-01"}, {"x-ratelimit-remaining": "9", "server": "x"})])
    payload = c.get("/api/v1/x/y")
    assert c.rate_limit() == {"x-ratelimit-remaining": "9"}
    line = provenance("GET", "/api/v1/x/y", payload, {"limit": 1}, mode="live")
    assert line.startswith("GET /api/v1/x/y?limit=1 pulled_at=") and "as_of=2026-01-01" in line
    assert line.endswith("rows=1 source=FinUties API")


@pytest.mark.parametrize("payload,expected", [
    ({"items": []}, "rows=empty"),
    ({"items": [{}, {}], "total": 9}, "rows=2 of 9 (partial: page with offset for more)"),
    ({"items": [{}, {}], "total": 2}, "rows=2"),
    ([{}, {}, {}], "rows=3"),
    ({"status": "online"}, "rows=object"),
    ({"recipes": [{}]}, "rows=1"),
    ({"data": {"markets": [{}, {}]}}, "rows=2"),
])
def test_provenance_row_labels(payload, expected):
    assert f" {expected} " in provenance("GET", "/p", payload, mode="live") + " "


def test_provenance_names_the_source_and_generated_at():
    line = provenance("GET", "/p", {"items": [{}], "source": "CFTC", "generated_at": "2026-01-02T00:00:00Z"}, mode="live")
    assert "generated_at=2026-01-02T00:00:00Z" in line and line.endswith("source=CFTC")


def test_explicit_empty_key_is_not_replaced_by_environment(monkeypatch):
    monkeypatch.setenv("FINUTIES_API_KEY", "env-key")
    c = FinUtiesClient(api_key="", base_url="https://api.example.test", mode="live", transport=FakeTransport([]))
    with pytest.raises(FinUtiesError, match="FINUTIES_API_KEY is not set"):
        c.get("/api/v1/auth/me")


def test_long_retry_after_is_not_waited_out():
    c, t = client([(429, {"detail": {"code": "RATE_LIMITED", "retry_at": 1}}, {"retry-after": "1800"})])
    with pytest.raises(FinUtiesError, match="RATE_LIMITED.*wait 1800 s") as err:
        c.get("/api/v2/brief", auth=False)
    assert err.value.status == 429 and err.value.retry_after == 1800
    assert [kind for kind, *_ in t.calls if kind == "sleep"] == []


def test_403_has_a_plain_hint():
    c, _ = client([(403, {}, {})])
    with pytest.raises(FinUtiesError, match="not allowed to read this route"):
        c.get("/api/v1/x/y")
