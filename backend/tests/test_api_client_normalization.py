"""
Unit & Integration Tests for API URL Normalization and Routing.
Verifies that VITE_API_BASE_URL normalization prevents duplicate '/api/api' paths under all URL variants.
"""
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def normalize_api_url_python_equivalent(raw_base: str) -> str:
    """Python equivalent of frontend/src/api/client.js normalization logic."""
    raw = (raw_base or "").strip().rstrip("/")
    if raw:
        if not raw.endswith("/api"):
            raw = f"{raw}/api"
    else:
        raw = "/api"
    return raw

@pytest.mark.parametrize("input_url,expected_output", [
    ("https://pharma-rca-backend.onrender.com", "https://pharma-rca-backend.onrender.com/api"),
    ("https://pharma-rca-backend.onrender.com/", "https://pharma-rca-backend.onrender.com/api"),
    ("https://pharma-rca-backend.onrender.com/api", "https://pharma-rca-backend.onrender.com/api"),
    ("https://pharma-rca-backend.onrender.com/api/", "https://pharma-rca-backend.onrender.com/api"),
    ("http://localhost:8000", "http://localhost:8000/api"),
    ("http://localhost:8000/", "http://localhost:8000/api"),
    ("http://localhost:8000/api", "http://localhost:8000/api"),
    ("http://localhost:8000/api/", "http://localhost:8000/api"),
    ("", "/api"),
    ("   ", "/api"),
    (None, "/api"),
])
def test_api_url_normalization_prevents_duplicate_api(input_url, expected_output):
    result = normalize_api_url_python_equivalent(input_url)
    assert result == expected_output
    # Assert that duplicate '/api/api' never occurs
    assert "/api/api" not in result

def test_api_endpoints_respond_at_canonical_paths():
    """Verifies that endpoints exist at canonical /api paths and not duplicated /api/api."""
    # Health probe
    res_health = client.get("/health")
    assert res_health.status_code == 200

    # LLM status
    res_llm = client.get("/api/llm/status")
    assert res_llm.status_code == 200

    # Investigations list
    res_inv = client.get("/api/investigations")
    assert res_inv.status_code == 200
    assert isinstance(res_inv.json(), list)

    # Duplicated path should return 404
    res_duplicate = client.get("/api/api/investigations")
    assert res_duplicate.status_code == 404
