import pytest
from app.services.banking import withdraw


# def test_successful_withdrawal(account_balance):
#     result = withdraw(account_balance, 5000)

#     assert result == 15000


# def test_insufficient_withdrawal(account_balance):
#     result = withdraw(account_balance, 25000)

#     assert result == "Insufficient funds. Current balance: 20000"


# def test_negative_withdrawal(account_balance):
#     result = withdraw(account_balance, -500)

#     assert result == "Withdrawal amount must be greater than zero."


# def test_zero_withdrawal(account_balance):
#     result = withdraw(account_balance, 0)

#     assert result == "Withdrawal amount must be greater than zero."

@pytest.mark.parametrize(
        "balance, amount, expected",
        [
            (20000,5000, 15000),
            (20000,10000, 10000),
            (20000,20000, 0),
            (20000,25000, "Insufficient funds. Current balance: 20000"),
            (20000,-500, "Withdrawal amount must be greater than zero."),
            (20000,0 , "Withdrawal amount must be greater than zero."),
        ]
)
def test_withdrawal_scenarios(balance, amount, expected):
    result = withdraw(balance, amount)
    assert result == expected