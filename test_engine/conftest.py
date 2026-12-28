import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.repositories.transaction_repository import clear_transactions


@pytest.fixture
def account_balance():
    return 20000

@pytest.fixture(autouse=True)
def reset_transactions():
    clear_transactions()

@pytest.fixture
def client():
    return TestClient(app)