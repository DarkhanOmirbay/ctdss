"""Exercise the finished HTTP contract against the built, historical football dataset."""
from concurrent.futures import ThreadPoolExecutor
import json
from html.parser import HTMLParser

from fastapi.testclient import TestClient
import pytest

from scout import config
from scout.api import create_app

pytestmark = pytest.mark.integration
REQUIRED = [config.DB_PATH] + [config.ARTIFACTS / f"{name}.parquet"
                               for name in ("snapshots", "modelling", "transfers")]


@pytest.fixture(scope="module")
def client():
    if not all(path.exists() for path in REQUIRED):
        pytest.skip("build data artifacts to run real API integration checks")
    with TestClient(create_app()) as http:
        yield http


def strict_json(response):
    assert response.status_code == 200, response.text
    def reject_constant(value):
        raise AssertionError(f"non-JSON constant: {value}")
    return json.loads(response.text, parse_constant=reject_constant)


def test_metadata_and_club_contract(client):
    meta = strict_json(client.get("/api/meta"))
    assert meta["snapshot_date"] == "2026-07-01"
    assert meta["default_club_id"] == 1025
    assert 1025 in [club["club_id"] for club in meta["clubs"]]
    assert len(meta["criteria"]) == len(meta["default_weights"]) == 6
    assert sum(meta["default_weights"]) == pytest.approx(1)
    club = strict_json(client.get("/api/club/1025"))
    assert "Bologna" in club["style"]["club"]
    assert sum(line["starters_needed"] for line in club["needs"]) == 11
    assert club["players"] and len(club["needs"]) == 6
    assert {"sell_candidates", "loan_candidates", "assumptions"} <= club.keys()
    assert client.get("/api/club/999999999").status_code == 404
    assert client.get("/api/club/not-a-number").status_code == 422


def test_default_shortlist_and_budget_comparison(client):
    result = strict_json(client.post("/api/shortlist", json={}))
    assert result["candidates"]
    assert result["weights"]["method"] == "AHP"
    assert result["weights"]["consistent"] is True
    assert result["comparison"]["reduced_budget_m"] == pytest.approx(8)
    for records, budget in [(result["candidates"], 10), (result["comparison"]["candidates"], 8)]:
        for player in records:
            assert player["club_id"] != 1025
            assert player["age"] <= 26
            assert player["fee_m"] <= budget
            assert player["minutes_share"] >= 0.5
            assert player["line"] == "Central midfield"
            assert 0 <= player["topsis"] <= 1
            assert 0 <= player["risk"] <= 1
        assert [p["topsis"] for p in records] == sorted([p["topsis"] for p in records], reverse=True)
    assert len(result["sensitivity"]) == 6


def test_no_affordable_players_is_a_valid_result(client):
    result = strict_json(client.post("/api/shortlist", json={"budget_m": 0.01}))
    assert result["candidates"] == []
    assert result["comparison"]["candidates"] == []
    assert result["filtered_out"]["not_dominated"] == 0
    assert sum(result["weights"]["values"]) == pytest.approx(1)


def test_direct_weights_with_zeros_and_invalid_club(client):
    result = strict_json(client.post("/api/shortlist", json={"weights": [0, 0, 0, 0, 1, 0]}))
    assert result["weights"]["method"] == "direct"
    assert result["weights"]["values"] == [0, 0, 0, 0, 1, 0]
    prices = [player["fee_m"] for player in result["candidates"]]
    assert prices == sorted(prices)
    assert client.post("/api/shortlist", json={"club_id": 999999999}).status_code == 422


def test_evidence_and_static_assets_are_served(client):
    required_reports = [config.REPORTS / name for name in ("results.json", "risk_results.json", "data_quality.json")]
    if not all(path.exists() for path in required_reports):
        pytest.skip("run evaluation to generate evidence reports")
    evidence = strict_json(client.get("/api/evidence"))
    assert {"growth", "risk", "quality"} == set(evidence)
    assert evidence["risk"]["test"]["metrics"]["p_risk"]["n"] > 0
    response = client.get("/")
    assert response.status_code == 200 and "text/html" in response.headers["content-type"]
    class Assets(HTMLParser):
        def __init__(self):
            super().__init__()
            self.paths = []
        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == "script" and "src" in attrs:
                self.paths.append(attrs["src"])
            if tag == "link" and attrs.get("rel") == "stylesheet":
                self.paths.append(attrs["href"])
    assets = Assets()
    assets.feed(response.text)
    assert assets.paths
    for path in assets.paths:
        assert client.get(path).status_code == 200, f"missing frontend asset {path}"


def test_simultaneous_reads_share_connection_safely(client):
    paths = ["/api/meta", "/api/club/1025", "/api/club/681", "/api/meta"]
    with ThreadPoolExecutor(max_workers=4) as workers:
        responses = list(workers.map(client.get, paths))
    results = [strict_json(response) for response in responses]
    assert results[0]["default_club_id"] == results[3]["default_club_id"]
    assert "Bologna" in results[1]["style"]["club"]
    assert results[2]["style"]["club"] == "Real Sociedad"
