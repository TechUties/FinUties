"""Fixture mode (FINUTIES_MODE=fixtures): synthetic answers, no key, no network."""
import json
from pathlib import Path

import pytest

from finuties_client import FIXTURES_DIR, FinUtiesClient, FinUtiesError, fixture_name, provenance
from series_data import BRENT, WTI, series_values

ROUTES = Path(__file__).resolve().parents[1] / "examples" / "routes.txt"


def fx() -> FinUtiesClient:
    return FinUtiesClient(api_key="", base_url="https://data.finuties.com", mode="fixtures")


def test_fixture_names():
    assert fixture_name("/") == "root.json"
    assert fixture_name("/health") == "health.json"
    assert fixture_name("/api/v1/cftc/legacy_futures-facts") == "api_v1_cftc_legacy_futures_facts.json"
    assert fixture_name("/api/v2/explain/data_aging") == "api_v2_explain_data_aging.json"


def test_every_fixture_is_marked_synthetic():
    files = sorted(FIXTURES_DIR.glob("*.json"))
    assert len(files) >= 10
    for f in files:
        assert json.loads(f.read_text("utf-8"))["synthetic"] is True, f.name


def test_keyed_route_needs_no_key_in_fixture_mode():
    c = fx()
    assert c.has_key and c.fixtures and c.api_key == ""
    payload = c.get("/api/v1/cftc/legacy_futures-facts", {"commodity": "WHEAT", "limit": 5})
    assert len(c.rows(payload)) == 5
    assert payload["total"] > 5 and payload["synthetic"] is True


def test_live_mode_without_key_still_refuses(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("FINUTIES_API_KEY", raising=False)
    c = FinUtiesClient(mode="live", transport=lambda *a: pytest.fail("no request expected"))
    assert not c.has_key
    with pytest.raises(FinUtiesError, match="FINUTIES_API_KEY is not set"):
        c.get("/api/v1/auth/me")


def test_mode_from_environment_and_bad_mode(monkeypatch):
    monkeypatch.setenv("FINUTIES_MODE", "fixtures")
    assert FinUtiesClient(api_key="").fixtures
    with pytest.raises(ValueError):
        FinUtiesClient(api_key="", mode="replay")


def test_match_picks_the_series_and_paging_works():
    c = fx()
    brent = series_values(c, BRENT, limit=50)
    wti = series_values(c, WTI, limit=50)
    assert len(brent) == len(wti) == 50
    assert brent != wti
    pages = list(c.iter_pages("/api/v1/economics/bls-series", {"series_id": "CUUR0000SA0"}, page_size=100, max_pages=3))
    assert [len(p) for p in pages] == [100, 30]


def test_error_fixture_raises_without_retry():
    with pytest.raises(FinUtiesError) as err:
        fx().get("/api/v1/cftc/no-such-resource", {"limit": 1})
    assert err.value.status == 404


def test_missing_fixture_is_a_clear_404():
    with pytest.raises(FinUtiesError, match="no fixture for /api/v1/unknown/route"):
        fx().get("/api/v1/unknown/route")


def test_fixtures_only_use_listed_routes():
    listed = {line.strip() for line in ROUTES.read_text().splitlines() if line.startswith("/")}
    for f in FIXTURES_DIR.glob("*.json"):
        for word in f.read_text("utf-8").split('"'):
            if word.startswith(("/api/v1/", "/api/v2/")):
                assert word.split("?")[0] in listed, f"{f.name}: {word}"


def test_provenance_names_fixture_source():
    line = provenance("GET", "/health", {"status": "online"}, mode="fixtures")
    assert "rows=object" in line and line.endswith("source=synthetic fixture (FINUTIES_MODE=fixtures), not real data")
