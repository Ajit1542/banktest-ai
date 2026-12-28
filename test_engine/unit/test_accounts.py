import pytest
from unittest.mock import patch
from app.services.accounts import get_account_balance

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
    