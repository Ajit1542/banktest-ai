def test_transfer_api(client):
    response = client.post("/transfer", json={"amount": 5000})

    assert response.status_code == 200
    assert response.json()["message"] == "Transfer completed"