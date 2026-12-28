from app.services.payment_gateway import payment_gateway

def withdraw(balance: float, amount: float):
    if amount <= 0:
        return "Withdrawal amount must be greater than zero."

    elif amount <= balance:
        return balance - amount

    else:
        return f"Insufficient funds. Current balance: {balance}"


def transfer_money(amount):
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
        response = payment_gateway(amount)

        if response == "Payment successful":
            return "Transfer completed"

        return "Transfer failed"
    except TimeoutError:
        raise TimeoutError("Gateway timeout")
    except ConnectionError:
        raise ConnectionError("Gateway connection error")
