import pytest
from app.services.banking import (
    transfer_money,
    AccountNotFoundError,
    IdempotencyConflictError,
    InsufficientFundsError)

from app.services.accounts import get_account


from_account = "ACC1001"
to_account = "ACC1002"

def test_transfer_from_account1_to_account2():

    
    result = transfer_money(
        from_account=from_account,
        to_account=to_account,
        amount=5000,
        idempotency_key="UNIT-IDMP-0001"
    )
    assert result == "Transfer completed"
    assert get_account(from_account) == 20000
    assert get_account(to_account) == 55000

def test_duplicate_transfer_same_idempotency_key():
    result1 = transfer_money(
        from_account=from_account,
        to_account=to_account,
        amount=5000,
        idempotency_key="UNIT-IDMP-0001"
        )
    result2 = transfer_money(
        from_account=from_account,
        to_account=to_account,
        amount=5000,
        idempotency_key="UNIT-IDMP-0001"
        )

    assert result1 == "Transfer completed"
    assert result2 ==  "Transfer completed"
     
    assert get_account(from_account) == 20000
    assert get_account(to_account) == 55000


def test_duplicate_transaction_different_amount():
    result = transfer_money(
        from_account=from_account,
        to_account=to_account,
        amount=5000,
        idempotency_key="UNIT-IDMP-0002"
    )
    assert result == "Transfer completed"
    with pytest.raises(
        IdempotencyConflictError,
        match="Idempotency key already used with a different request."
    ):
        transfer_money(
        from_account=from_account,
        to_account=to_account,
        amount=15000,
        idempotency_key="UNIT-IDMP-0002"
    )
    
    assert get_account(from_account) == 20000
    assert get_account(to_account) == 55000

def test_transfer_insufficient_balance():
    with pytest.raises(
        InsufficientFundsError,
        match="Insufficient funds."
    ):
        transfer_money(
            from_account=from_account,
            to_account=to_account,
            amount=30000,
            idempotency_key="UNIT-IDMP-0003"
        )
    assert get_account(from_account) == 25000
    assert get_account(to_account) == 50000

def test_transfer_sender_account_not_found():
    with pytest.raises(
        AccountNotFoundError,
        match="Sender account not found."
    ):
        transfer_money(
            from_account="ACC9999",
            to_account="ACC1002",
            amount=5000,
            idempotency_key="UNIT-IDMP-0004"
        )
    assert get_account("ACC1002")==50000
    assert get_account("ACC9999") is None

def test_transfer_receiver_account_not_found():
    with pytest.raises(
        AccountNotFoundError,
        match="Receiver account not found."
        ):
            transfer_money(
                from_account="ACC1001",
                to_account="ACC9999",
                amount=5000,
                idempotency_key="UNIT-IDMP-0005"
            )
    assert get_account("ACC1001")==25000
    assert get_account("ACC9999") is None

def test_transfer_same_sender_receiver_account():
    with pytest.raises(
        ValueError,
        match="Sender and receiver accounts must be different."
        ):
            transfer_money(
                from_account="ACC1001",
                to_account="ACC1001",
                amount=5000,
                idempotency_key="UNIT-IDMP-0006"
            )
    assert get_account("ACC1001")==25000

def test_transfer_zero_amount():
    with pytest.raises(
        ValueError,
        match="Transfer amount must be greater than zero."
        ):
            transfer_money(
                from_account="ACC1001",
                to_account="ACC1002",
                amount=0,
                idempotency_key="UNIT-IDMP-0007"
            )
    assert get_account("ACC1001")==25000
    assert get_account("ACC1002")==50000


def test_transfer_negative_amount():
    with pytest.raises(
        ValueError,
        match="Transfer amount must be greater than zero."
        ):
            transfer_money(
                from_account="ACC1001",
                to_account="ACC1002",
                amount=-500,
                idempotency_key="UNIT-IDMP-0008"
            )
    assert get_account("ACC1001")==25000
    assert get_account("ACC1002")==50000


def test_transfer_boolean_amount():
    with pytest.raises(
        TypeError,
        match="Transfer amount must be an integer."
        ):
            transfer_money(
                from_account="ACC1001",
                to_account="ACC1002",
                amount=True,
                idempotency_key="UNIT-IDMP-0008"
            )
    assert get_account("ACC1001")==25000
    assert get_account("ACC1002")==50000


def test_transfer_float_amount():
    with pytest.raises(
        TypeError,
        match="Transfer amount must be an integer."
        ):
            transfer_money(
                from_account="ACC1001",
                to_account="ACC1002",
                amount=5000.50,
                idempotency_key="UNIT-IDMP-0008"
            )
    assert get_account("ACC1001")==25000
    assert get_account("ACC1002")==50000


def test_transfer_string_amount():
    with pytest.raises(
        TypeError,
        match="Transfer amount must be an integer."
        ):
            transfer_money(
                from_account="ACC1001",
                to_account="ACC1002",
                amount="5000",
                idempotency_key="UNIT-IDMP-0008"
            )
    assert get_account("ACC1001")==25000
    assert get_account("ACC1002")==50000


def test_transfer_missing_amount():
    with pytest.raises(
        ValueError,
        match="Transfer amount must be provided."
        ):
            transfer_money(
                from_account="ACC1001",
                to_account="ACC1002",
                amount=None,
                idempotency_key="UNIT-IDMP-0008"
            )
    assert get_account("ACC1001")==25000
    assert get_account("ACC1002")==50000
