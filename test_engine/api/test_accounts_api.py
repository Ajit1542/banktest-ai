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