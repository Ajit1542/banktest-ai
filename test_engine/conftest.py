import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.repositories.transaction_repository import clear_transactions
from app.repositories.account_repository import accounts

@pytest.fixture
def account_balance():
    return 20000

@pytest.fixture(autouse=True)
def reset_transactions():
    clear_transactions()

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture(autouse=True)
def reset_accounts():
    accounts.clear()
    accounts.update({
        "ACC1001": 25000,
        "ACC1002": 50000,
        "ACC1003": 75000,
        "ACC1004": 0
    })