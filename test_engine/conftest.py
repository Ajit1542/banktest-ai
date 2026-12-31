import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import (
    configure_database,
    TEST_DATABASE_PATH,
    get_connection
)

from app.core.init_db import create_tables
from app.repositories.account_repository import create_account

@pytest.fixture
def account_balance():
    return 20000



@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture(autouse=True)
def reset_database():
    configure_database(TEST_DATABASE_PATH)

    create_tables()

    with get_connection() as conn:
        conn.execute("DELETE FROM transactions")
        conn.execute("DELETE FROM accounts")
        conn.execute("DELETE FROM test_cases")

    create_account("ACC1001", 25000)
    create_account("ACC1002", 50000)
    create_account("ACC1003", 75000)
    create_account("ACC1004", 0)

@pytest.fixture(autouse=True)
def setup_test_cases():
    with get_connection() as conn:
        conn.execute("DELETE FROM test_cases")

    yield

    with get_connection() as conn:
        conn.execute("DELETE FROM test_cases")