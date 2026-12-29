import pytest
from unittest.mock import patch
from app.services.accounts import (
    get_account,
    get_account_balance,
    open_account,
    AccountAlreadyExistsError
)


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
 
