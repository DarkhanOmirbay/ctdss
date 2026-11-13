import io
import shutil
from pathlib import Path

from PIL import Image

from .conftest import CLINICIAN, PATIENT, ROOT, login, run


def _jpeg() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (64, 48), (200, 120, 40)).save(buf, "JPEG")
    return buf.getvalue()


def test_reference_data(client):
    login(client, PATIENT)
    assert client.get("/api/persona").json()["hba1c"] == 6.9
    scenarios = client.get("/api/scenarios").json()
    meals = client.get("/api/meals").json()
    assert [s["id"] for s in scenarios] == ["E1", "E2", "E3", "E4", "E5"]
    assert len(meals) == 30
    # same ISO format as the meal list, so the dashboard can preselect the scenario's meal
    meal_times = {m["time"] for m in meals}
    assert all(s["meal_time"] in meal_times for s in scenarios if s["meal_time"])
    assert scenarios[0]["analysis_time"] == "2022-04-03T13:45:00"
    window = client.get("/api/glucose", params={"end": "2022-04-03T13:45:00", "hours": 6}).json()
    assert window["points"] and window["points"][-1]["t"] <= "2022-04-03T13:45:00"
    assert any(m["meal_type"] == "lunch" for m in window["meals"])


def test_memory_changes_the_advice(client):
    login(client, PATIENT)
    e1 = run(client, "E1")["payload"]["output"]
    assert e1["action"] == "post_meal_walk"
    fb = client.post(f"/api/recommendations/{e1['recommendation_id']}/feedback",
                     json={"response": "dismissed", "note": "I can't walk after lunch, I'm at work."})
    assert fb.status_code == 200 and "walking" in fb.json()["barriers"]
    assert run(client, "E2")["payload"]["output"]["decision"] == "no_action"
    e3 = run(client, "E3")["payload"]
    assert e3["output"]["action"] == "swap_alternative"
    assert "salad bowl" in e3["output"]["message"]
    memory = client.get("/api/memory").json()
    assert memory["long_term"]["preferences"] == {"barrier:walking": "after lunch at work"}
    assert memory["working"]["expires_in_seconds"] > 0
    # list columns are stored as JSON text but must reach the client as arrays
    lt = memory["long_term"]
    assert all(isinstance(m["foods"], list) for m in lt["meals"])
    assert any("burrito" in m["foods"] for m in lt["meals"])
    assert all(isinstance(r["rules"], list) for r in lt["recommendations"])
    assert "walking" in lt["feedback"][0]["barriers"]
    runs = client.get("/api/ward/runs").json()
    assert [r["scenario_id"] for r in runs] == ["E3", "E2", "E1"]
    assert runs[-1]["status"] == "dismissed"


def test_escalation_reaches_the_clinician(client):
    login(client, PATIENT)
    e4 = run(client, "E4")
    assert e4["escalation_id"] is not None
    assert e4["payload"]["output"]["decision"] == "safety_alert_and_professional_review"
    graph = client.get(f"/api/ward/runs/{e4['id']}/graph.png")
    assert graph.status_code == 200 and graph.headers["content-type"] == "image/png"
    client.post("/api/auth/logout")

    login(client, CLINICIAN)
    escalations = client.get("/api/clinician/escalations", params={"status": "open"}).json()
    assert len(escalations) == 1
    eid = escalations[0]["id"]
    assert "low glucose" in client.get(f"/api/clinician/escalations/{eid}").json()["reason"]
    pdf = client.get(f"/api/clinician/escalations/{eid}/pdf")
    assert pdf.headers["content-type"] == "application/pdf" and pdf.content.startswith(b"%PDF")
    assert client.post(f"/api/clinician/escalations/{eid}/review").json()["status"] == "reviewed"
    actions = {a["action"] for a in client.get("/api/clinician/audit").json()}
    assert {"login", "ward_run", "view_escalation", "download_pdf", "review_escalation"} <= actions


def test_feedback_only_for_coaching(client):
    login(client, PATIENT)
    rec = run(client, "E5")["payload"]["output"]["recommendation_id"]
    r = client.post(f"/api/recommendations/{rec}/feedback", json={"response": "accepted"})
    assert r.status_code == 409
    assert client.post("/api/recommendations/9999/feedback", json={"response": "accepted"}).status_code == 404


def test_custom_runs_are_validated(client):
    login(client, PATIENT)
    assert client.post("/api/ward/runs", data={"analysis_time": "2030-01-01T00:00"}).status_code == 422
    r = client.post("/api/ward/runs", data={"analysis_time": "2022-04-03T13:45", "meal_time": "2022-04-03T09:00"})
    assert r.status_code == 422 and "No meal" in r.json()["detail"]
    assert client.post("/api/ward/runs", data={"scenario_id": "E9"}).status_code == 422
    custom = run(client, analysis_time="2022-04-05T13:59", meal_time="2022-04-05T11:59",
                 text="Salad bowl with chicken. No rice.")
    assert custom["payload"]["output"]["decision"] == "no_action"


def test_uploads_are_validated(client):
    login(client, PATIENT)
    bad = client.post("/api/ward/runs", data={"scenario_id": "E1"},
                      files={"photo": ("meal.jpg", b"not an image", "image/jpeg")})
    assert bad.status_code == 422 and "image" in bad.json()["detail"]
    gif = client.post("/api/ward/runs", data={"scenario_id": "E1"}, files={"photo": ("meal.gif", b"GIF89a", "image/gif")})
    assert gif.status_code == 422


def test_photos_are_kept_only_with_consent(client, settings_env):
    login(client, PATIENT)
    uploads = settings_env / "uploads"
    run(client, "E1", files={"photo": ("meal.jpg", _jpeg(), "image/jpeg")})
    assert not any(uploads.rglob("*.jpg"))
    run(client, "E1", consent_media="true", files={"photo": ("meal.jpg", _jpeg(), "image/jpeg")})
    assert len(list((uploads / "P036").glob("*.jpg"))) == 1


def test_voice_note_upload(client):
    login(client, PATIENT)
    wav = (ROOT / "engine" / "data" / "demo_inputs" / "voice_lunch_2022-04-07.wav").read_bytes()
    out = run(client, "E3", use_scenario_media="false", files={"voice": ("note.wav", wav, "audio/wav")})
    assert out["payload"]["perception"]["voice"] is not None
    if shutil.which("ffmpeg"):
        bad = client.post("/api/ward/runs", data={"scenario_id": "E3"},
                          files={"voice": ("note.webm", b"garbage", "audio/webm")})
        assert bad.status_code == 422


def test_forget_erases_memory_and_history(client):
    login(client, PATIENT)
    rec = run(client, "E1")["payload"]["output"]["recommendation_id"]
    client.post(f"/api/recommendations/{rec}/feedback", json={"response": "dismissed", "note": "at work"})
    assert client.delete("/api/memory").status_code == 204
    memory = client.get("/api/memory").json()
    assert all(v == 0 for v in memory["long_term"]["counts"].values())
    assert client.get("/api/ward/runs").json() == []


def test_dataset_photos_cannot_escape_the_folder(client):
    login(client, PATIENT)
    ok = client.get("/api/photos/00000039-PHOTO-2022-4-3-11-45-0.jpg")
    assert ok.status_code == 200 and ok.headers["content-type"] == "image/jpeg"
    for name in ("..%2F..%2Fbackend%2Fapp%2Fmain.py", "evil.png", "00000039-PHOTO-2022-4-3-11-45-0.jpg%00.png"):
        assert client.get(f"/api/photos/{name}").status_code == 404
