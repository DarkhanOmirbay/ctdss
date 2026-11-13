from .conftest import CLINICIAN, PATIENT, login


def test_health_reports_dependencies(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["database"] == "ok" and body["redis"] == "ok"
    assert body["models"] == "disabled"


def test_login_sets_httponly_session_cookie(client):
    r = client.post("/api/auth/login", json={"username": "Patient", "password": PATIENT[1]})
    assert r.status_code == 200
    assert r.json()["role"] == "patient"
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie
    assert client.get("/api/auth/me").json()["patient_id"] == "P036"


def test_wrong_password_is_rejected(client):
    r = client.post("/api/auth/login", json={"username": "patient", "password": "nope"})
    assert r.status_code == 401
    assert client.get("/api/auth/me").status_code == 401


def _fail(client, username: str) -> int:
    return client.post("/api/auth/login", json={"username": username, "password": "wrong"}).status_code


def test_failed_logins_lock_the_account(client):
    for _ in range(5):
        assert _fail(client, "patient") == 401
    # locked for the rest of the window, even with the right password; other accounts still work
    assert client.post("/api/auth/login", json={"username": "patient", "password": PATIENT[1]}).status_code == 429
    login(client, CLINICIAN)


def test_failed_logins_are_limited_per_client(client):
    # guessing across many accounts from one address
    for i in range(8):
        assert _fail(client, f"user{i}") == 401
    assert client.post("/api/auth/login", json={"username": "clinician", "password": CLINICIAN[1]}).status_code == 429


def test_successful_logins_are_not_limited(client):
    for _ in range(12):
        login(client, PATIENT)


def test_endpoints_require_a_session(client):
    for path in ("/api/persona", "/api/glucose", "/api/memory", "/api/clinician/escalations"):
        assert client.get(path).status_code == 401, path


def test_tampered_token_is_rejected(client):
    client.cookies.set("ward_session", "not-a-real-token")
    assert client.get("/api/auth/me").status_code == 401


def test_roles_are_enforced(client):
    login(client, PATIENT)
    assert client.get("/api/clinician/escalations").status_code == 403
    client.post("/api/auth/logout")
    login(client, CLINICIAN)
    assert client.post("/api/ward/runs", data={"scenario_id": "E1"}).status_code == 403
    assert client.get("/api/memory").status_code == 403


def test_logout_ends_the_session(client):
    login(client, PATIENT)
    assert client.post("/api/auth/logout").status_code == 204
    assert client.get("/api/auth/me").status_code == 401
