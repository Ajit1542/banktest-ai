from app.repositories.account_repository import(
    get_account,
    create_account,
    AccountAlreadyExistsError
)
from app.repositories.transaction_repository import get_account_transactions



def get_account_balance(account_id: str)-> int:
    """
    Get the balance of a specific account.
    Args:
        account_id (str): The account ID to retrieve the balance for.
    Returns:
        int|None: The account balance if found, otherwise ValueError.
    """
    account_balance = get_account(account_id)

    if account_balance is None:
        raise ValueError("Account Not Found.")
    return account_balance

def get_account_transaction_history(account_id: str) -> list[dict]:

    if get_account(account_id) is None:
        raise ValueError("Account Not Found.")

    transactions = get_account_transactions(account_id)

    for transaction in transactions:
        if transaction["from_account"] == account_id:
            transaction_type = "DEBIT"
        else:
            transaction_type = "CREDIT"

        transaction["type"] = transaction_type

    return transactions

def open_account(account_id: str, initial_balance: int, conn=None) -> str:
    if not isinstance(account_id, str) or not account_id.strip():
        raise ValueError("Account ID must be a non-empty string.")

    if isinstance(initial_balance, bool) or not isinstance(initial_balance, int):
        raise TypeError("Initial balance must be an integer.")

    if initial_balance < 0:
        raise ValueError("Initial balance cannot be negative.")
    
    account_id = account_id.strip()
    create_account(account_id, initial_balance, conn=conn)
    return "Account Created!!"


        
    

