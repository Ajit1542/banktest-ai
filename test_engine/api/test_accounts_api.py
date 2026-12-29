import pytest

def test_get_account_balance(client):
    account_id = "ACC1001"

    response = client.get(f"/accounts/{account_id}/balance")

    assert response.status_code == 200
    assert response.json() == {
        "account_id": "ACC1001",
        "balance": 25000
    }

def test_get_account_balance_not_found(client):
    account_id = "ACC9999"
    
    response = client.get(f"/accounts/{account_id}/balance")
    
    assert response.status_code == 404
    assert response.json() == {
    "detail": "Account Not Found."
}

def test_get_account_balance_zero_balance(client):
    acccount_id = "ACC1004"
    response = client.get(f"/accounts/{acccount_id}/balance")
    assert response.status_code == 200
    assert response.json() == {
        "account_id": "ACC1004",
        "balance": 0
    }

def test_create_account_successfully(client):
    payload={
        "account_id": "ACC1005",
        "initial_balance": 20000
    }
    response = client.post("/accounts",json = payload)
    assert response.status_code == 201
    assert response.json() == {
            "account_id": "ACC1005",
            "balance": 20000,
            "message":"Account Created!!"
        }

def test_create_account_with_zero_balance(client):
    payload = {
        "account_id": "ACC1005",
        "initial_balance": 0
    }

    response = client.post("/accounts", json=payload)

    assert response.status_code == 201
    assert response.json()["balance"] == 0
    
def test_create_account_duplicate_returns_conflict(client):
    account_id = "ACC1005"
    payload = {
        "account_id": account_id,
        "initial_balance": 20000,
    }

    first = client.post("/accounts", json=payload)
    second = client.post("/accounts", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409

@pytest.mark.parametrize(
        "initial_balance,expected_status_code",
        [(-2000,422),
         (5000.50,422),
         ("5000",422),
          (True,422)  
        ]
)
def test_create_account_with_unproccesable_amounts(client,initial_balance,expected_status_code):
    account_id = "ACC1005"
    payload = {
        "account_id": account_id,
        "initial_balance": initial_balance,
    }

    response = client.post("/accounts", json=payload)

    assert response.status_code == expected_status_code
    assert isinstance(response.json()["detail"], list)

def test_create_account_with_missing_account_id(client):
    payload = {
        "initial_balance": 50000,
    }

    response = client.post("/accounts", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"]

def test_get_account_transactions_empty(client):
    account_id = "ACC1004"
    response = client.get(f"/accounts/{account_id}/transactions")
    assert response.status_code == 200
    assert response.json() == {
        "account_id": "ACC1004",
        "transactions": []
    }
def test_get_account_transactions_not_found(client):
    account_id = "ACC9999"
    response = client.get(f"/accounts/{account_id}/transactions")
    assert response.status_code == 404
    assert response.json() == {
    "detail": "Account Not Found."
    }

def test_accounts_transactions_history_with_type_debit(client):
    payload = {
        "idempotency_key": "TXN-IDMP-00001",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount": 5000
    }
    post_response = client.post("/transfer",json=payload)
    assert post_response.status_code ==200
    assert post_response.json() == {
                            "message": "Transfer completed"
                            }
    account_id = payload["from_account"]
    get_response = client.get(f"/accounts/{account_id}/transactions")
    assert get_response.status_code == 200
    data = get_response.json()
    assert data["account_id"] == account_id
    assert len(data["transactions"]) > 0
    transaction = data["transactions"][0]
    assert transaction["from_account"] == payload["from_account"]
    assert transaction["to_account"] == payload["to_account"]
    assert transaction["amount"] == payload["amount"]
    assert transaction["type"] == "DEBIT"

def test_accounts_transactions_history_with_type_credit(client):
    payload = {
        "idempotency_key": "TXN-IDMP-00002",
        "from_account": "ACC1002",
        "to_account": "ACC1001",
        "amount": 3000
    }
    post_response = client.post("/transfer",json=payload)
    assert post_response.status_code ==200
    assert post_response.json() == {
                            "message": "Transfer completed"
                            }
    account_id = payload["to_account"]
    get_response = client.get(f"/accounts/{account_id}/transactions")
    assert get_response.status_code == 200
    data = get_response.json()
    assert data["account_id"] == account_id
    assert len(data["transactions"]) > 0
    transaction = data["transactions"][0]
    assert transaction["from_account"] == payload["from_account"]
    assert transaction["to_account"] == payload["to_account"]
    assert transaction["amount"] == payload["amount"]
    assert transaction["type"] == "CREDIT"

def test_accounts_transactions_history_with_multiple_transactions(client):
    payload1 = {
        "idempotency_key": "TXN-IDMP-00001",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount": 5000
    }
    payload2 = {
        "idempotency_key": "TXN-IDMP-00002",
        "from_account": "ACC1003",
        "to_account": "ACC1001",
        "amount": 3000
    }
    transaction_1 = client.post("/transfer",json=payload1)
    assert transaction_1.status_code ==200
    assert transaction_1.json() == {
                            "message": "Transfer completed"
                            }
    
    transaction_2 = client.post("/transfer",json=payload2)
    assert transaction_2.status_code ==200
    assert transaction_2.json() == {
                            "message": "Transfer completed"
                            }
    
    account_id = "ACC1001"
    get_response = client.get(f"/accounts/{account_id}/transactions")
    assert get_response.status_code == 200
    data = get_response.json()

    assert data["account_id"] == account_id
    assert len(data["transactions"]) ==2

    transaction1 = data["transactions"][0]
    assert transaction1["from_account"] == payload2["from_account"]
    assert transaction1["to_account"] == payload2["to_account"]
    assert transaction1["amount"] == payload2["amount"]
    assert transaction1["type"] == "CREDIT"

    transaction2 = data["transactions"][1]
    assert transaction2["from_account"] == payload1["from_account"]
    assert transaction2["to_account"] == payload1["to_account"]
    assert transaction2["amount"] == payload1["amount"]
    assert transaction2["type"] == "DEBIT"

    assert transaction1["transaction_id"]
    assert transaction2["transaction_id"]