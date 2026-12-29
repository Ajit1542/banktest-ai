import pytest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch
from app.repositories.account_repository import get_account
from app.repositories.transaction_repository import get_transaction
from app.repositories.account_repository import (
    update_account_balance
)
from app.services.banking import transfer_money
from app.core.logger import get_logger

logger = get_logger(__name__)

def test_transfer_api(client):
    payload = {
        "idempotency_key": "INT-TXN-001",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount": 5000
    }

    response = client.post("/transfer", json=payload)
    
    txn = get_transaction("INT-TXN-001")
    assert get_transaction("INT-TXN-002") is None
    assert txn is not None
    assert response.status_code == 200
    assert response.json()["message"] == "Transfer completed"
    assert get_account("ACC1001") == 20000
    assert get_account("ACC1002") == 55000
    assert txn["status"] == "SUCCESS"
    assert txn["amount"] == 5000
    assert txn["from_account"] == "ACC1001"
    assert txn["to_account"] == "ACC1002"

@patch("app.services.banking.save_transaction")
def test_transfer_rollback_when_transaction_save_fails(mock,client,):
    payload = {
            "idempotency_key": "INT-TXN-001",
            "from_account": "ACC1001",
            "to_account": "ACC1002",
            "amount": 5000
        }
    mock.side_effect= RuntimeError("Database unavailable")
    with pytest.raises(RuntimeError, match="Database unavailable"):
        client.post("/transfer",json=payload)

    # assert response.status_code == 500
    assert get_account("ACC1001") == 25000
    assert get_account("ACC1002") == 50000


def test_concurrent_transfers(client):
    update_account_balance("ACC1001", 10000)
    barrier = Barrier(2)
    payload1 = {
            "idempotency_key": "INT-TXN-001",
            "from_account": "ACC1001",
            "to_account": "ACC1002",
            "amount": 8000
            }
    payload2 = {
            "idempotency_key": "INT-TXN-002",
            "from_account": "ACC1001",
            "to_account": "ACC1002",
            "amount": 8000
            }
    def make_transfer(payload):
        barrier.wait()
        return client.post("/transfer", json=payload)
    
    with ThreadPoolExecutor(max_workers=2) as executor:
        future1 = executor.submit(make_transfer, payload1)
        future2 = executor.submit(make_transfer, payload2)

        response1 = future1.result()
        response2 = future2.result()

    statuses = sorted([response1.status_code, response2.status_code])

    assert statuses == [200, 409]

    assert get_account("ACC1001") == 2000
    assert get_account("ACC1002") == 58000
    txn1 = get_transaction("INT-TXN-001")
    txn2 = get_transaction("INT-TXN-002")

    assert (txn1 is not None) + (txn2 is not None) == 1


def test_transfer_logs_unexpected_exception(monkeypatch, caplog):

    def mock_save_transaction(*args, **kwargs):
        raise RuntimeError("Database failure")

    monkeypatch.setattr(
        "app.services.banking.save_transaction",
        mock_save_transaction
    )
    with pytest.raises(RuntimeError) as exc_info:
        transfer_money(
            from_account="ACC1001",
            to_account="ACC1002",
            amount=5000,
            idempotency_key="LOG-TEST-001"
        )

    assert str(exc_info.value) == "Database failure"
    assert "Unexpected error during money transfer" in caplog.text
    assert any(
        record.exc_info is not None
        for record in caplog.records
    )
    assert get_account("ACC1001") == 25000
    assert get_account("ACC1002") == 50000
