import pytest
from unittest.mock import patch
from app.services.accounts import (
    get_account,
    get_account_balance,
    open_account,
    get_account_transaction_history,
)
from app.repositories.account_repository import AccountAlreadyExistsError

# Existing account returns the correct balance.
@patch("app.services.accounts.get_account")
def test_accounts_existing_account(mock_get_account):
    mock_get_account.return_value = 50000
    result = get_account_balance("ACC1001")
    assert result == 50000

# Non-existing account raises ValueError.
@patch("app.services.accounts.get_account")
def test_accounts_missing_account(mock_get_account):
    mock_get_account.return_value = None
    with pytest.raises(ValueError, match="Account Not Found."):
        get_account_balance("ACC9999")

#  Account with zero balance is treated as a valid account.
@patch("app.services.accounts.get_account")
def test_accounts_zero_balance(mock_get_account):
    mock_get_account.return_value = 0
    result = get_account_balance("ACC1002")
    assert result == 0



def test_open_account_success():
    result = open_account("ACC1005",15000)
    assert result == "Account Created!!"
    assert get_account_balance("ACC1005")==15000

def test_open_account_duplicate():
    open_account("ACC1005", 15000)
    with pytest.raises(
        AccountAlreadyExistsError,
    ):
        open_account("ACC1005",20000)
    assert get_account_balance("ACC1005")==15000

def test_open_account_zero_balance():
    result = open_account("ACC1005",0)
    assert result == "Account Created!!"
    assert get_account_balance("ACC1005")== 0

@pytest.mark.parametrize(
    "initial_balance, expected_exception",
    [
        (-500, ValueError),
        (500.50, TypeError),
        ("5000", TypeError),
        (True, TypeError),
    ]
)
def test_open_account_invalid_balance(
    initial_balance,
    expected_exception
):
    with pytest.raises(expected_exception):
        open_account("ACC1005", initial_balance)

    assert get_account("ACC1005") is None
 

@patch("app.services.accounts.get_account_transactions")
@patch("app.services.accounts.get_account")
def test_accounts_transactions_history_with_no_transaction(
    mock_get_account,
    mock_get_transactions
):
    mock_get_account.return_value = 25000
    mock_get_transactions.return_value = []

    result = get_account_transaction_history("ACC1001")

    assert result == []
    mock_get_account.assert_called_once_with("ACC1001")
    mock_get_transactions.assert_called_once_with("ACC1001")

   
@patch("app.services.accounts.get_account_transactions")
@patch("app.services.accounts.get_account")

def test_accounts_transactions_history_with_type_debit(
    mock_get_account,
    mock_get_transactions
):
    mock_get_account.return_value = 25000
    mock_get_transactions.return_value = [{
    "transaction_id": "TXN001",
    "from_account": "ACC1001",
    "to_account": "ACC1002",
    "amount": 5000,
    "status": "SUCCESS",
    "message": "Transfer completed"
    }]

    result = get_account_transaction_history("ACC1001")

    assert result[0]["type"] == "DEBIT"
    assert result[0]["transaction_id"] == "TXN001"
    assert result[0]["amount"] == 5000
    mock_get_account.assert_called_once_with("ACC1001")
    mock_get_transactions.assert_called_once_with("ACC1001")


@patch("app.services.accounts.get_account_transactions")
@patch("app.services.accounts.get_account")
def test_accounts_transactions_history_with_type_credit(
    mock_get_account,
    mock_get_transactions
):
    mock_get_account.return_value = 25000
    mock_get_transactions.return_value = [{
    "transaction_id": "TXN001",
    "from_account": "ACC1002",
    "to_account": "ACC1001",
    "amount": 5000,
    "status": "SUCCESS",
    "message": "Transfer completed"
    }]

    result = get_account_transaction_history("ACC1001")

    assert result[0]["type"] == "CREDIT"
    assert result[0]["transaction_id"] == "TXN001"
    assert result[0]["amount"] == 5000
    mock_get_account.assert_called_once_with("ACC1001")
    mock_get_transactions.assert_called_once_with("ACC1001")

@patch("app.services.accounts.get_account_transactions")
@patch("app.services.accounts.get_account")
def test_accounts_transactions_history_with_non_existent_account(
    mock_get_account,
    mock_get_transactions
):
    mock_get_account.return_value = None

    with pytest.raises(ValueError, match="Account Not Found."):
        get_account_transaction_history("ACC9999")

    mock_get_account.assert_called_once_with("ACC9999")
    mock_get_transactions.assert_not_called()

@patch("app.services.accounts.get_account_transactions")
@patch("app.services.accounts.get_account")

def test_accounts_transactions_history_with_multiple_transactions(
    mock_get_account,
    mock_get_transactions
):
    mock_get_account.return_value = 23000
    mock_get_transactions.return_value = [{
        "transaction_id": "TXN001",
        "from_account": "ACC1001",
        "to_account": "ACC1002",
        "amount": 5000,
        "status": "SUCCESS",
        "message": "Transfer completed"
    },
    {
        "transaction_id": "TXN002",
        "from_account": "ACC1003",
        "to_account": "ACC1001",
        "amount": 3000,
        "status": "SUCCESS",
        "message": "Transfer completed"
        },]

    result = get_account_transaction_history("ACC1001")
    assert len(result) ==2
    assert result[0]["type"] == "DEBIT"
    assert result[0]["transaction_id"] == "TXN001"
    assert result[0]["amount"] == 5000
    assert result[1]["type"] == "CREDIT"
    assert result[1]["transaction_id"] == "TXN002"
    assert result[1]["amount"] == 3000
    mock_get_account.assert_called_once_with("ACC1001")
    mock_get_transactions.assert_called_once_with("ACC1001")
