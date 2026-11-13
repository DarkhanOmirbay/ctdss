"""Assignment 4 Decision Lab API: WSM/TOPSIS ranking, validation, exports and the link to Ward's analyses."""
from .conftest import CLINICIAN, PATIENT, login, run


def _body(client, scenario_id="baseline", **overrides) -> dict:
    setup = client.get("/api/decision/setup").json()
    keys = [c["key"] for c in setup["criteria"]]
    scenario = next(s for s in setup["scenarios"] if s["id"] == scenario_id)
    body = {
        "alternatives": [{"alternative_id": a["alternative_id"], "values": {k: a[k] for k in keys}}
                         for a in setup["alternatives"]],
        "weights": {c["key"]: c["weight"] for c in setup["criteria"]},
        "scenario": {k: v for k, v in scenario.items() if k != "rationale"},
    }
    body.update(overrides)
    return body


def test_setup_requires_a_session(client):
    assert client.get("/api/decision/setup").status_code == 401
    login(client, CLINICIAN)  # any signed-in role may use the lab
    setup = client.get("/api/decision/setup").json()
    assert len(setup["alternatives"]) == 5 and len(setup["criteria"]) == 5
    assert abs(sum(c["weight"] for c in setup["criteria"]) - 1) < 1e-12
    assert set(setup["presets"]) == {"Baseline", "Time-focused", "Relevance-focused"}


def test_baseline_ranking_and_intermediates(client):
    login(client, PATIENT)
    r = client.post("/api/decision/analyze", json=_body(client))
    assert r.status_code == 200, r.text
    res = r.json()
    assert res["status"] == "ranked" and res["policy_version"] == "ward-mcdm-v1"
    assert res["wsm_ranking"]["winners"] == ["A2"] and res["topsis_ranking"]["winners"] == ["A5"]
    cmp = res["comparison"]
    rows = dict(zip(cmp["index"], cmp["data"]))
    wsm = cmp["columns"].index("WSM score")
    assert abs(rows["A2"][wsm] - 0.7235714285714285) < 1e-12
    # every step of both methods is returned
    for table in ("X", "U", "Q"):
        assert res[table]["columns"] == ["relevance", "preference", "support", "time_min", "effort"]
    assert {"R", "V", "ideals", "distances", "norms"} <= set(res["topsis"])


def test_weight_presets_change_the_winner(client):
    login(client, PATIENT)
    res = client.post("/api/decision/analyze", json=_body(client, weights={
        "relevance": 0.7, "preference": 0.1, "support": 0.1, "time_min": 0.05, "effort": 0.05})).json()
    assert res["wsm_ranking"]["winners"] == res["topsis_ranking"]["winners"] == ["A1"]


def test_invalid_inputs_are_reported_not_ranked(client):
    login(client, PATIENT)
    body = _body(client)
    body["alternatives"][0]["values"]["relevance"] = None
    body["weights"]["effort"] = 0.5
    r = client.post("/api/decision/analyze", json=body)
    assert r.status_code == 422
    errors = r.json()["detail"]["errors"]
    assert any("A1 / relevance" in e for e in errors)
    body = _body(client)
    body["alternatives"] = body["alternatives"][:4]
    assert client.post("/api/decision/analyze", json=body).status_code == 422


def test_safety_gate_blocks_ranking(client):
    login(client, PATIENT)
    res = client.post("/api/decision/analyze", json=_body(client, "safety")).json()
    assert res["status"] == "blocked" and "comparison" not in res
    assert len(res["eligibility"]["excluded"]["data"]) == 5


def test_exports_and_weight_normalisation(client):
    login(client, PATIENT)
    csv = client.post("/api/decision/export?format=csv", json=_body(client))
    assert csv.status_code == 200 and csv.headers["content-type"].startswith("text/csv")
    assert csv.text.count("\n") == 6
    js = client.post("/api/decision/export?format=json", json=_body(client))
    assert js.json()["comparison"]["index"] == ["A1", "A2", "A3", "A4", "A5"]
    w = client.post("/api/decision/normalize-weights", json={"weights": {"a": 2, "b": 2}}).json()["weights"]
    assert w == {"a": 0.5, "b": 0.5}
    assert client.post("/api/decision/normalize-weights", json={"weights": {"a": 0}}).status_code == 422


def test_context_follows_wards_latest_analysis(client):
    login(client, PATIENT)
    assert client.get("/api/decision/context").json()["scenario"] is None
    e1 = run(client, "E1")["payload"]["output"]
    client.post(f"/api/recommendations/{e1['recommendation_id']}/feedback",
                json={"response": "dismissed", "note": "I can't walk after lunch, I'm at work."})
    run(client, "E3")
    ctx = client.get("/api/decision/context").json()
    s = ctx["scenario"]
    assert ctx["run"]["scenario_id"] == "E3"
    assert s["status"] == "routine_eligible" and s["walking_feasible"] is False and s["starch_present"]
    body = _body(client, scenario={k: v for k, v in s.items() if k not in ("rationale", "evidence")})
    res = client.post("/api/decision/analyze", json=body).json()
    assert res["status"] == "ranked" and "A1" not in res["eligibility"]["eligible_ids"]
    run(client, "E4")  # a safety alert upstream blocks the ranking
    assert client.get("/api/decision/context").json()["scenario"]["status"] == "safety_alert"


def test_context_is_for_patients(client):
    login(client, CLINICIAN)
    assert client.get("/api/decision/context").status_code == 403
