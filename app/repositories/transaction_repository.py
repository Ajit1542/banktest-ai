transactions= {}
transactions_repo={}
def get_transaction(idempotency_key: str):
    """
    Retrieve a transaction by its idempotency key.

    Args:
        idempotency_key (str): The unique idempotency key for the transaction.

    Returns:
        dict or None: The transaction details if found, otherwise None.
    """
    return transactions.get(idempotency_key)


def save_transaction(idempotency_key: str, transaction: dict):
    """
    Save a transaction with its idempotency key in transactions dictionary
    and Save the transaction with transaction_id in repo.

    Args:
        idempotency_key (str): The unique idempotency key for the transaction.
        transaction (dict): The transaction details to be saved.
    """
    transactions[idempotency_key] = transaction
    transaction_id = transaction["transaction_id"]
    transactions_repo[transaction_id] = transaction


def clear_transactions():
    """
    Clear all stored transactions. This is useful for testing purposes.
    """
    transactions.clear()
    transactions_repo.clear()


