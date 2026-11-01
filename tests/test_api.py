"""HTTP input boundaries and JSON serialization; no trained model required."""
from datetime import date

from fastapi.testclient import TestClient
import numpy as np
import pandas as pd
import pytest

from scout.api import clean_json, create_app


def missing_loader():
    raise FileNotFoundError("Build the data first")


def test_unbuilt_project_has_actionable_error():
    with TestClient(create_app(missing_loader)) as client:
        response = client.get("/api/health")
        assert response.status_code == 503
        assert "Build the data first" in response.json()["detail"]


@pytest.mark.parametrize("body", [
    {"budget_m": -1}, {"min_share": 2}, {"club_id": 0}, {"line": "not a line"},
    {"weights": [1, 1, 1, 1, 1, 1]}, {"weights": [-1, 0, 0, 0, 0, 2]},
    {"weights": [1]}, {"budget_m": "nan"}, {"unknown_option": True},
])
def test_invalid_requests_fail_before_scoring(body):
    with TestClient(create_app(missing_loader)) as client:
        assert client.post("/api/shortlist", json=body).status_code == 422


def test_absent_measurements_are_json_null():
    assert clean_json({"values": [np.nan, np.inf, pd.NaT, pd.NA], "n": np.int64(2),
                       "date": date(2026, 7, 1)}) == {
        "values": [None, None, None, None], "n": 2, "date": "2026-07-01"}


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity"])
def test_nonfinite_json_input_returns_validation_error(value):
    with TestClient(create_app(missing_loader)) as client:
        response = client.post("/api/shortlist", content='{"budget_m": ' + value + '}',
                               headers={"content-type": "application/json"})
        assert response.status_code == 422
        assert response.json()["detail"]
