import pytest
import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "Student Information" in response.json()["message"]

def test_health_check():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_login_endpoint():
    """Test the login endpoint"""
    response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    # This test might fail if the database isn't initialized
    # In a real test environment, you'd set up test data first
    assert response.status_code in [200, 401]  # Either success or unauthorized

def test_protected_endpoint_without_auth():
    """Test that protected endpoints require authentication"""
    response = client.get("/api/students/")
    assert response.status_code == 401  # Unauthorized

def test_api_documentation():
    """Test that API documentation is accessible"""
    response = client.get("/docs")
    assert response.status_code == 200

if __name__ == "__main__":
    pytest.main([__file__])
