from fastapi.testclient import TestClient
from app.main import app
import pytest

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Staples ATV Sentinel API"}

def test_process_scan():
    # Provide a mock UPC
    payload = {"upc": "718103164478"}
    
    # Testing the endpoint
    response = client.post("/api/v1/scans", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    
    # Check that caching, ESP and attachments data are integrated
    assert data["upc"] == "718103164478"
    assert "sales_pitch" in data
    assert len(data["esp_options"]) > 0
    assert len(data["recommended_attachments"]) > 0
    
    # Test caching - second request should return the exact same data faster (cache hit)
    response2 = client.post("/api/v1/scans", json=payload)
    assert response2.status_code == 200
    assert response2.json() == data

