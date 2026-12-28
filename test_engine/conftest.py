import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def account_balance():
    return 20000


@pytest.fixture
def client():
    return TestClient(app)