"""
Pytest configuration and shared fixtures.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import create_application


@pytest.fixture
def app():
    """Create FastAPI application for testing."""
    return create_application()


@pytest.fixture
def client(app):
    """Create test client."""
    return TestClient(app)
