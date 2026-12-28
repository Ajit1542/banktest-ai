
import pytest
from unittest.mock import patch


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Banking API"}

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_transfer_money_endpoint(client):
    response = client.post("/transfer", json={"idempotency_key": "API-TXN-001", "amount": 0})
    assert response.json()["detail"][0]["type"] == "greater_than"
    assert response.status_code == 422  # Unprocessable Entity due to validation error

@pytest.mark.parametrize(
        "gateway_response, expected_status, expected_response",
        [
            ("Payment successful",200, {"message": "Transfer completed"}),
            ("Payment failed", 400, {"detail": "Transfer failed"}),
            (TimeoutError("Gateway timeout"), 504, {"detail": "Gateway timeout"}),
            (ConnectionError("Gateway connection error"), 503, {"detail": "Gateway connection error"}),
        ]
)

@patch("app.services.banking.payment_gateway")
def test_transfer_api(mock_gateway,client,gateway_response, expected_status, expected_response):
    mock_gateway.side_effect = [gateway_response]
    response = client.post("/transfer", json={"amount": 5000, "idempotency_key": "API-TXN-001"})
    assert response.status_code == expected_status
    assert response.json() == expected_response
    mock_gateway.assert_called_once_with(5000)

@patch("app.services.banking.payment_gateway")
def test_api_duplicate_transaction_same_key(mock_gateway, client):
    mock_gateway.return_value = "Payment successful"
    payload = {
    "idempotency_key": "API-DUP-001",
    "amount": 5000
    }
    response1 = client.post("/transfer", json=payload)
    response2 = client.post("/transfer", json=payload)

    assert response1.status_code == 200
    assert response1.json() == {"message": "Transfer completed"}
    assert response2.status_code == 200
    assert response2.json() == {"message": "Transfer completed"}
    mock_gateway.assert_called_once_with(5000)

@patch("app.services.banking.payment_gateway")
def test_api_duplicate_transaction_different_amount(mock_gateway, client):
    mock_gateway.return_value = "Payment successful"
    payload1 = {
        "idempotency_key": "API-DUP-002",
        "amount": 5000}
    payload2 = {
        "idempotency_key": "API-DUP-002",
        "amount": 1000}

    response1 = client.post("/transfer", json=payload1)
    response2 = client.post("/transfer", json=payload2)

    assert response1.status_code == 200
    assert response1.json() == {"message": "Transfer completed"}
    assert response2.status_code == 409
    assert response2.json() == {"detail": "Idempotency key already used with a different amount."}

    mock_gateway.assert_called_once_with(5000)

@pytest.mark.parametrize(
    "request_payload, expected_http_status_code",
    [
        ({"idempotency_key":None, "amount": 5000}, 422),  # None idempotency_key
        ({"amount": 5000}, 422),  # Missing idempotency_key
        ({}, 422),  # Missing both idempotency_key and amount
        ({"idempotency_key":"API-TXN-002", "amount": None}, 422),  # Missing amount
        ({"idempotency_key":"API-TXN-003", "amount": -100}, 422),  # Negative amount
        ({"idempotency_key":"API-TXN-004", "amount": 0}, 422),  # Zero amount

    ]
)
@patch("app.services.banking.payment_gateway")
def test_transfer_api_invalid_request(mock_gateway, client, request_payload, expected_http_status_code):
    mock_gateway.return_value = "Payment successful"
    response = client.post("/transfer", json=request_payload)
    assert response.status_code == expected_http_status_code
    mock_gateway.assert_not_called()