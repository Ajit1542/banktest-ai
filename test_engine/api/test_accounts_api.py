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