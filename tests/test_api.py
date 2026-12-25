import pytest
from fastapi.testclient import TestClient

from app.main import app, limiter, stats

ADMIN = {"X-Admin-Key": "admin-key-789"}


@pytest.fixture(autouse=True)
def clean_state():
    # runs before every test so tests don't affect each other
    limiter.clients.clear()
    stats.reset()


@pytest.fixture
def client():
    return TestClient(app)


def test_no_key_blocked_after_5(client):
    codes = [client.get("/hello").status_code for _ in range(7)]
    assert codes == [200, 200, 200, 200, 200, 429, 429]


def test_blocked_response_has_retry_after(client):
    for _ in range(5):
        client.get("/hello")
    response = client.get("/hello")
    assert response.status_code == 429
    assert "retry-after" in response.headers
    assert response.json()["error"] == "Too Many Requests"


def test_pro_key_allows_20(client):
    headers = {"X-API-Key": "pro-key-456"}
    codes = [client.get("/hello", headers=headers).status_code for _ in range(22)]
    assert codes[:20] == [200] * 20
    assert codes[20:] == [429, 429]


def test_invalid_key_gets_401(client):
    response = client.get("/hello", headers={"X-API-Key": "wrong-key"})
    assert response.status_code == 401


def test_docs_never_blocked(client):
    codes = [client.get("/docs").status_code for _ in range(10)]
    assert codes == [200] * 10


def test_users_have_separate_counters(client):
    free = {"X-API-Key": "free-key-123"}
    pro = {"X-API-Key": "pro-key-456"}
    for _ in range(6):
        client.get("/hello", headers=free)
    assert client.get("/hello", headers=free).status_code == 429
    assert client.get("/hello", headers=pro).status_code == 200


def test_admin_wrong_key_gets_403(client):
    response = client.get("/admin/stats", headers={"X-Admin-Key": "wrong"})
    assert response.status_code == 403


def test_admin_stats_counts_requests(client):
    for _ in range(7):
        client.get("/hello")
    data = client.get("/admin/stats", headers=ADMIN).json()
    assert data["total_requests"] == 7
    assert data["allowed"] == 5
    assert data["blocked"] == 2


def test_admin_reset_clears_everything(client):
    for _ in range(7):
        client.get("/hello")
    client.post("/admin/reset", headers=ADMIN)
    assert client.get("/hello").status_code == 200
    data = client.get("/admin/stats", headers=ADMIN).json()
    assert data["total_requests"] == 1