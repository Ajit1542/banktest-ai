
from app.core.database import get_connection

def get_transaction(idempotency_key: str,conn = None) -> dict | None:
    """
    Retrieve a transaction by its idempotency key.

    Args:
        idempotency_key (str): The unique idempotency key for the transaction.

    Returns:
        dict or None: The transaction details if found, otherwise None.
    """
    if conn is not None:
        row = conn.execute(
            "SELECT * FROM transactions WHERE idempotency_key = ?",
            (idempotency_key,)
            ).fetchone()
        return dict(row) if row else None

    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM transactions WHERE idempotency_key = ?",
            (idempotency_key,)
        ).fetchone()

        if row:
            return dict(row)
        return None

def save_transaction(idempotency_key: str, transaction: dict, conn=None) -> bool:
    """
    Save a transaction with its idempotency key and transaction_id in SQLite.

    Args:
        idempotency_key (str): The unique idempotency key for the transaction.
        transaction (dict): The transaction details to be saved.
    """

    if conn is not None:
        conn.execute(
            """
            INSERT INTO transactions (
            transaction_id,
            idempotency_key,
            from_account,
            to_account,
            amount,
            status,
            message
            )
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            (transaction["transaction_id"],idempotency_key,transaction["from_account"],transaction["to_account"],
            transaction["amount"],transaction["status"],transaction["message"] )
            )
        return True

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO transactions (
            transaction_id,
            idempotency_key,
            from_account,
            to_account,
            amount,
            status,
            message
        )
        VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            (transaction["transaction_id"],idempotency_key,transaction["from_account"],transaction["to_account"],
            transaction["amount"],transaction["status"],transaction["message"] )
        )
    return True


def clear_transactions() -> None:
    """
    Clear all stored transactions. This is useful for testing purposes.
    """
    with get_connection() as conn:
        conn.execute("DELETE FROM transactions")