"""
Basic tests for main application.
"""

from fastapi.testclient import TestClient

from app.main import create_application


def test_root_endpoint():
    """Test root endpoint returns correct response."""
    app = create_application()
    client = TestClient(app)
    
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"


def test_health_check():
    """Test health check endpoint."""
    app = create_application()
    client = TestClient(app)
    
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
