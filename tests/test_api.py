import pytest
from fastapi.testclient import TestClient
from api.main import app
from tests.test_extractors import create_mock_pdf_with_action

client = TestClient(app)


def test_health_liveness():
    response = client.get("/api/v1/health/liveness")
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["status"] == "UP"


def test_health_readiness():
    response = client.get("/api/v1/health/readiness")
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["status"] == "READY"


def test_scan_url_endpoint():
    response = client.post("/api/v1/scan/url", json={"url": "https://example.com"})
    assert response.status_code == 200
    json_data = response.json()
    assert "verdict" in json_data
    assert "threat_score" in json_data
    assert json_data["modality"] == "URL"
    assert "sha256_hash" in json_data


def test_scan_file_pdf_endpoint():
    pdf_bytes = create_mock_pdf_with_action()
    response = client.post(
        "/api/v1/scan/file",
        files={"file": ("suspicious_invoice.pdf", pdf_bytes, "application/pdf")}
    )
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["modality"] == "PDF"
    assert "verdict" in json_data
    assert "threat_score" in json_data


def test_scan_file_empty_bad_request():
    response = client.post(
        "/api/v1/scan/file",
        files={"file": ("empty.pdf", b"", "application/pdf")}
    )
    assert response.status_code == 400


def test_ssrf_blocked_localhost():
    response = client.post("/api/v1/scan/url", json={"url": "http://localhost:8501/admin"})
    assert response.status_code == 400
    assert "SSRF" in response.json()["detail"]


def test_ssrf_blocked_private_ip():
    response = client.post("/api/v1/scan/url", json={"url": "http://192.168.1.1/router"})
    assert response.status_code == 400
    assert "SSRF" in response.json()["detail"]


def test_ssrf_blocked_cloud_metadata():
    response = client.post("/api/v1/scan/url", json={"url": "http://169.254.169.254/latest/meta-data"})
    assert response.status_code == 400
    assert "SSRF" in response.json()["detail"]

