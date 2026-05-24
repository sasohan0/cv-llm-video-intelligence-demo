from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_rejects_unsupported_file_type(tmp_path):
    client = TestClient(app)
    response = client.post(
        "/api/jobs",
        files={"file": ("bad.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 400
