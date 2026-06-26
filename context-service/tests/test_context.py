import pytest
from fastapi.testclient import TestClient
from main import app
from app.config import settings

client = TestClient(app)
HEADERS = {"X-API-Key": settings.API_KEY}

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200

def test_get_context_no_auth():
    response = client.get("/api/v1/context")
    assert response.status_code in (401, 403)

def test_get_context_with_auth():
    response = client.get("/api/v1/context", headers=HEADERS)
    assert response.status_code == 200

def test_update_context_adds_history():
    initial_history = client.get("/api/v1/context/history", headers=HEADERS).json()
    initial_history_len = len(initial_history)
    
    payload = {
        "user_id": "test_user",
        "persona_name": "Test Persona",
        "system_instruction": "Test Instructions",
        "user_context": "Test Context"
    }
    response = client.post("/api/v1/context", json=payload, headers=HEADERS)
    assert response.status_code == 200
    
    new_history = client.get("/api/v1/context/history", headers=HEADERS).json()
    assert len(new_history) == initial_history_len + 1

def test_get_prompt_format():
    response = client.get("/api/v1/context/prompt", headers=HEADERS)
    assert response.status_code == 200
    prompt = response.json()["prompt"]
    assert "====================================" in prompt
    assert "Test Persona" in prompt

def test_context_lock():
    # Lock context
    res = client.post("/api/v1/context/lock", headers=HEADERS)
    assert res.status_code == 200
    
    # Try updating (should fail with 423 Locked)
    payload = {
        "user_id": "test",
        "persona_name": "test",
        "system_instruction": "test",
        "user_context": "test"
    }
    fail_res = client.post("/api/v1/context", json=payload, headers=HEADERS)
    assert fail_res.status_code == 423
    
    # Unlock
    client.post("/api/v1/context/unlock", headers=HEADERS)
    
    # Try updating again (should pass)
    pass_res = client.post("/api/v1/context", json=payload, headers=HEADERS)
    assert pass_res.status_code == 200

def test_load_template():
    response = client.post("/api/v1/context/load-template/Doctor", headers=HEADERS)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["persona_name"] == "Medical Professional"

def test_metrics_and_audit():
    metrics = client.get("/metrics", headers=HEADERS)
    assert metrics.status_code == 200
    assert metrics.json()["requests"] > 0
    
    audit = client.get("/audit", headers=HEADERS)
    assert audit.status_code == 200
    assert len(audit.json()) > 0
