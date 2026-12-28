from app.services.payment_gateway import payment_gateway
from app.repositories.transaction_repository import get_transaction, save_transaction
def withdraw(balance: float, amount: float):
    if amount <= 0:
        return "Withdrawal amount must be greater than zero."

    elif amount <= balance:
        return balance - amount

    else:
        return f"Insufficient funds. Current balance: {balance}"


def transfer_money(amount, idempotency_key: str):
    #check missing amount
    if amount is None:
        raise ValueError("Transfer amount must be provided.")
    #reject boolean and non-numeric values
    if isinstance(amount,bool) or not isinstance(amount,(int,float)):
        raise TypeError("Transfer amount must be a number.") 
    #reject negative and zero values
    
    if amount <= 0:
        raise ValueError("Transfer amount must be greater than zero.")
    try:
        # Check if the transaction with the given idempotency key already exists
        existing_transaction = get_transaction(idempotency_key)
        if existing_transaction:
            if existing_transaction["amount"] != amount:
                raise ValueError("Idempotency key already used with a different amount.")
            return existing_transaction["message"]
        
        response = payment_gateway(amount)

        if response == "Payment successful":
            save_transaction(idempotency_key, {"idempotency_key": idempotency_key,"amount": amount,"message": "Transfer completed"})
            # result = get_transaction(idempotency_key)
            return "Transfer completed"

        return "Transfer failed"
    except TimeoutError:
        raise TimeoutError("Gateway timeout")
    except ConnectionError:
        raise ConnectionError("Gateway connection error")
