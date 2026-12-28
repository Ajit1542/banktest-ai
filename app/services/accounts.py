from app.repositories.account_repository import get_account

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