from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def test_transfer_api(client):
    response = client.post("/transfer", json={"idempotency_key": "INT-TXN-001", "amount": 5000})
    assert response.status_code == 200
    assert response.json()["message"] == "Transfer completed"