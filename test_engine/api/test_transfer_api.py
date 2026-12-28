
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