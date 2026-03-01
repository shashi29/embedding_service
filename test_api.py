from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient


@patch("app.core.model.model_manager.load")
def get_client(mock_load):
    from app.main import app
    return TestClient(app)


def test_health():
    client = get_client()
    r = client.get("/health")
    assert r.status_code == 200


def test_score_requires_body():
    client = get_client()
    r = client.post("/api/v1/score", json={})
    assert r.status_code == 422


def test_batch_limit():
    client = get_client()
    r = client.post("/api/v1/score/batch", json={
        "job_description": "x" * 20,
        "resumes": ["y" * 20] * 1001,
    })
    assert r.status_code == 422
