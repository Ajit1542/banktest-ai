import pytest
from unittest.mock import patch
from app.repositories.account_repository import get_account
from app.repositories.transaction_repository import get_transaction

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
