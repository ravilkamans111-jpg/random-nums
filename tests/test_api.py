from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_generate_ok():
    r = client.post(
        "/api/v1/generate", json={"num_from": 1, "num_to": 10, "count": 5}
    )
    assert r.status_code == 200
    body = r.json()
    assert len(body["numbers"]) == 5
    assert all(1 <= n <= 10 for n in body["numbers"])
    assert "id" in body and "generated_at" in body


def test_invalid_range():
    r = client.post("/api/v1/generate", json={"num_from": 10, "num_to": 1})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "invalid_range"


def test_invalid_count():
    r = client.post(
        "/api/v1/generate", json={"num_from": 1, "num_to": 10, "count": 10_000_000}
    )
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "invalid_count"


def test_bound_out_of_limits():
    r = client.post(
        "/api/v1/generate",
        json={"num_from": 0, "num_to": 999_999_999_999},
    )
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "bound_out_of_limits"


def test_body_validation_error():
    r = client.post("/api/v1/generate", json={"num_from": "abc", "num_to": 10})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"


def test_history_flow():
    client.delete("/api/v1/history")
    client.post("/api/v1/generate", json={"num_from": 1, "num_to": 6, "count": 1})
    r = client.get("/api/v1/history")
    assert r.status_code == 200
    assert len(r.json()["items"]) == 1

    r = client.get("/api/v1/history/latest")
    assert r.status_code == 200


def test_history_empty_error():
    client.delete("/api/v1/history")
    r = client.get("/api/v1/history/latest")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "history_empty"


def test_rate_limit(monkeypatch):
    from src.core import config
    from src.main import create_app

    monkeypatch.setattr(config.settings, "rate_limit_per_minute", 3)
    limited = TestClient(create_app())

    codes = [
        limited.post("/api/v1/generate", json={"num_from": 1, "num_to": 5}).status_code
        for _ in range(6)
    ]
    assert codes.count(200) == 3
    assert codes[-1] == 429

    body = limited.post("/api/v1/generate", json={"num_from": 1, "num_to": 5}).json()
    assert body["error"]["code"] == "rate_limited"

    # health is exempt
    assert limited.get("/api/health").status_code == 200
