import pytest
from fastapi.testclient import TestClient

from app.main import app, latest


@pytest.fixture
def client():
    latest.clear()
    return TestClient(app)

