import pytest
from unittest.mock import patch
from app.services.banking import transfer_money

#----- test case1 : for transfer_money function -----
@pytest.mark.parametrize(
        "gateway_response, expected",
        [
            ("Payment successful", "Transfer completed"),
            ("Payment failed", "Transfer failed"),
        ]
)

@patch('app.services.banking.payment_gateway')
def test_transfer(mock_gateway,gateway_response, expected):
    mock_gateway.side_effect = [gateway_response]
    result = transfer_money(5000, "UNIT-TXN-001")
    mock_gateway.assert_called_once_with(5000)
    assert result == expected

@pytest.mark.parametrize(
    "gateway_exception, expected_message",
    [
        (TimeoutError("Gateway timeout"), "Gateway timeout"),
        (ConnectionError("Gateway connection error"), "Gateway connection error"),
    ]
)
@patch("app.services.banking.payment_gateway")
def test_transfer_gateway_exceptions(
    mock_gateway, gateway_exception, expected_message
):
    mock_gateway.side_effect = [gateway_exception]

    with pytest.raises(type(gateway_exception), match=expected_message):
        transfer_money(5000, "UNIT-TXN-001")

    mock_gateway.assert_called_once_with(5000)

#----- test case2 : for transfer_money function for invalid input -----    
@pytest.mark.parametrize(
    "amount,expected_exception",
    [
        (None, ValueError),
        (True, TypeError),
        ("5000", TypeError),
        (0, ValueError),
        (-500, ValueError)
    ]
)
@patch('app.services.banking.payment_gateway')
def test_transfer_invalid_input(mock_gateway, amount, expected_exception):
    with pytest.raises(expected_exception):
        transfer_money(amount, "UNIT-TXN-001")
    mock_gateway.assert_not_called()

@patch("app.services.banking.payment_gateway")
def test_duplicate_transaction_same_key(mock_gateway):
    mock_gateway.return_value = "Payment successful"
    result1 = transfer_money(5000, "DUP-TXN-001")
    result2 = transfer_money(5000, "DUP-TXN-001")

    assert result1 == "Transfer completed"
    assert result2 == "Transfer completed"

    mock_gateway.assert_called_once_with(5000)

@patch("app.services.banking.payment_gateway")
def test_duplicate_transaction_different_amount(mock_gateway):
    mock_gateway.return_value = "Payment successful"

    result = transfer_money(5000, "DUP-TXN-002")

    assert result == "Transfer completed"

    with pytest.raises(
        ValueError,
        match="Idempotency key already used with a different amount."
    ):
        transfer_money(1000, "DUP-TXN-002")

    mock_gateway.assert_called_once_with(5000)

@patch("app.services.banking.payment_gateway")
def test_different_keys_same_amount(mock_gateway):
    mock_gateway.return_value = "Payment successful"
    result1 = transfer_money(5000, "DIFF-TXN-001")
    result2 = transfer_money(5000, "DIFF-TXN-002")

    assert result1 == "Transfer completed"
    assert result2 == "Transfer completed"
    assert mock_gateway.call_count == 2