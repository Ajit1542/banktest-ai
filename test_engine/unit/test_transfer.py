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
    result = transfer_money(5000)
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
        transfer_money(5000)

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
        transfer_money(amount)
    mock_gateway.assert_not_called()