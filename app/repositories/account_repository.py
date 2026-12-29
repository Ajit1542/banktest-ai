import sqlite3
from app.core.database import get_connection

class AccountAlreadyExistsError(ValueError):
    pass

def get_account(account_id: str,conn=None) -> int | None:
    """
    Get the account details 
    Args: account_number (str): The account number to retrieve details for.
          conn : - If conn is provided, execute the SELECT query using that connection.
                - If conn is not provided, open a connection using get_connection()
    Returns: int|None: The account balance if found, otherwise None.
    """
    if conn is not None:
        row = conn.execute(
            "SELECT balance FROM accounts WHERE account_id = ?",
                (account_id,)
            ).fetchone()
        return row["balance"] if row else None
    
    with get_connection() as conn:
        row = conn.execute(
            "SELECT balance FROM accounts WHERE account_id = ?",
            (account_id,)
        ).fetchone()
        
        if row:
            return row["balance"]
        return None

def update_account_balance(account_id: str, new_balance: int,conn = None) -> bool:
    """
    Update the account_balance.
    Args: account_id (str): The account number to update balance.
          new_balance (int): The amount to be added/deducted in/from account
    Returns : True:  if updated.
              False: if the account doesn't exist
    """
    if conn is not None:
        cursor = conn.execute(
            "UPDATE accounts SET balance = ? WHERE account_id = ?",
            (new_balance, account_id)
                )
        return cursor.rowcount > 0
    
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE accounts SET balance = ? WHERE account_id = ?",
            (new_balance, account_id)
        )
        return cursor.rowcount > 0

def create_account(account_id: str, balance: int, conn=None) -> bool:
    """
    Create a new account with an initial balance.
    Args:
        account_id (str): The unique account ID.
        balance (int): The initial balance for the account.
    Returns:
        bool: True after successful insertion.
    """
    if conn is not None:
        try:
            conn.execute(
                "INSERT INTO accounts (account_id, balance) VALUES (?, ?)",
                (account_id, balance)
                )
        except sqlite3.IntegrityError as exc:
            raise AccountAlreadyExistsError(
                f"Account '{account_id}' already exists."
            ) from exc
        
        return True
    
    with get_connection() as conn:
        try:
            conn.execute(
                "INSERT INTO accounts (account_id, balance) VALUES (?, ?)",
                (account_id, balance)
            )
        except sqlite3.IntegrityError as exc:
                    raise AccountAlreadyExistsError(
                        f"Account '{account_id}' already exists."
                    ) from exc
    return True

