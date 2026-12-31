from concurrent.futures import ThreadPoolExecutor
from uuid import UUID

from app.repositories.account_repository import get_account

def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the BankTest API"}

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_transfer_api_success(client):
    payload = {
        "idempotency_key": "API-TRANSFER-001",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount": 5000
    }

    response = client.post("/transfer", json=payload)

    assert response.status_code == 200

    assert response.json() == {
        "message": "Transfer completed"
    }

    assert get_account("ACC1001") == 20000
    assert get_account("ACC1002") == 55000

def test_transfer_api_zero_amount(client):
    payload = {
        "idempotency_key": "API-TRANSFER-002",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount": 0
    }
    response = client.post("/transfer", json=payload)
    assert response.status_code == 422
    assert response.json()["detail"]
    assert get_account("ACC1001") == 25000
    assert get_account("ACC1002") == 50000

def test_transfer_api_negative_amount(client):
    payload = {
        "idempotency_key": "API-TRANSFER-003",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount": -5000
    }
    response = client.post("/transfer", json=payload)
    assert response.status_code == 422
    assert response.json()["detail"]
    assert get_account("ACC1001") == 25000
    assert get_account("ACC1002") == 50000

def test_transfer_api_missing_amount(client):
    payload = {
        "idempotency_key": "API-TRANSFER-004",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
    }
    response = client.post("/transfer", json=payload)
    assert response.status_code == 422
    assert response.json()["detail"]
    assert get_account("ACC1001") == 25000
    assert get_account("ACC1002") == 50000

def test_transfer_api_boolean_amount(client):
    payload = {
        "idempotency_key": "API-TRANSFER-005",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount":True
    }
    response = client.post("/transfer", json=payload)
    assert response.status_code == 422
    assert response.json()["detail"]
    assert get_account("ACC1001") == 25000
    assert get_account("ACC1002") == 50000

def test_transfer_api_float_amount(client):
    payload = {
        "idempotency_key": "API-TRANSFER-006",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount":5000.50
    }
    response = client.post("/transfer", json=payload)
    assert response.status_code == 422
    assert response.json()["detail"]
    assert get_account("ACC1001") == 25000
    assert get_account("ACC1002") == 50000

def test_transfer_api_insufficient_balance(client):
    payload = {
            "idempotency_key": "API-TRANSFER-007",
            "from_account": "ACC1001",
            "to_account": "ACC1002",
            "amount":30000
        }
    response = client.post("/transfer", json=payload)
    assert response.status_code == 409
    assert response.json()["detail"]
    assert get_account("ACC1001") == 25000
    assert get_account("ACC1002") == 50000

def test_transfer_api_sender_not_found(client):
    payload = {
            "idempotency_key": "API-TRANSFER-008",
            "from_account": "ACC9999",
            "to_account": "ACC1002",
            "amount":5000
        }
    response = client.post("/transfer", json=payload)
    assert response.status_code == 404
    assert response.json()["detail"]
    assert get_account("ACC999") is None
    assert get_account("ACC1002") == 50000

def test_transfer_api_receiver_not_found(client):
    payload = {
            "idempotency_key": "API-TRANSFER-009",
            "from_account": "ACC1001",
            "to_account": "ACC9999",
            "amount":5000
        }
    response = client.post("/transfer", json=payload)
    assert response.status_code == 404
    assert response.json()["detail"]
    assert get_account("ACC1001") == 25000
    assert get_account("ACC9999") is None

def test_transfer_same_sender_receiver_account(client):
    payload = {
                "idempotency_key": "API-TRANSFER-0010",
                "from_account": "ACC1001",
                "to_account": "ACC1001",
                "amount":5000
            }
    response = client.post("/transfer", json=payload)
    assert response.status_code == 409
    assert response.json()["detail"]
    assert get_account("ACC1001") == 25000

def test_transfer_api_duplicate_request_same_key(client):
    payload = {
        "idempotency_key": "API-TRANSFER-011",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount":5000
    }
    response1 = client.post("/transfer", json=payload)
    response2 = client.post("/transfer", json=payload)
    assert response1.status_code == 200
    assert response1.json()=={"message":"Transfer completed"}
    assert response2.status_code == 200
    assert response2.json()=={"message":"Transfer completed"}
    assert get_account("ACC1001") == 20000
    assert get_account("ACC1002") == 55000


def test_transfer_api_same_key_different_amount(client):
    payload1 = {
        "idempotency_key": "API-TRANSFER-012",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount":5000
    }
    payload2 = {
        "idempotency_key": "API-TRANSFER-012",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount":15000
    }
    response1 = client.post("/transfer", json=payload1)
    response2 = client.post("/transfer", json=payload2)
    assert response1.status_code == 200
    assert response1.json()=={"message":"Transfer completed"}
    assert response2.status_code == 409
    assert response2.json()["detail"]
    assert get_account("ACC1001") == 20000
    assert get_account("ACC1002") == 55000

def test_request_id_in_response_header(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert "X-Request-ID" in response.headers


def test_concurrent_request_ids_are_unique(client):
    def make_request():
        return client.get("/health")

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [
            executor.submit(make_request)
            for _ in range(5)
        ]

        responses = [future.result() for future in futures]

    request_ids = [
        response.headers["X-Request-ID"]
        for response in responses
    ]

    assert all(response.status_code == 200 for response in responses)
    assert len(request_ids) == 5
    assert len(set(request_ids)) == 5

    for request_id in request_ids:
        UUID(request_id)