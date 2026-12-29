from uuid import uuid4

from app.repositories.account_repository import (
    get_account,
    update_account_balance
)
from app.repositories.transaction_repository import(
    get_transaction,
    save_transaction
)
from app.core.database import get_connection
from app.core.logger import get_logger

logger = get_logger(__name__)

class AccountNotFoundError(LookupError):
    pass


class InsufficientFundsError(ValueError):
    pass


class IdempotencyConflictError(ValueError):
    pass


def withdraw(balance: float, amount: float):
    if amount <= 0:
        return "Withdrawal amount must be greater than zero."
    elif amount <= balance:
        return balance - amount
    else:
        return f"Insufficient funds. Current balance: {balance}"


def transfer_money(
    from_account : str,
    to_account : str,
    amount : int,
    idempotency_key : str
):
    try:
        logger.info("Transfer request received")
        # 1. Validate amount
        if amount is None:
            raise ValueError("Transfer amount must be provided.")

        if isinstance(amount, bool) or not isinstance(amount, int):
            raise TypeError("Transfer amount must be an integer.")

        if amount <= 0:
            raise ValueError("Transfer amount must be greater than zero.")

        # 2. Validate sender and receiver are different
        if from_account == to_account:
            raise ValueError("Sender and receiver accounts must be different.")

        # 3. Check idempotency
        with get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            existing_transactions =get_transaction(idempotency_key,conn)

            if existing_transactions:
                same_request=(
                    existing_transactions["from_account"] == from_account
                    and existing_transactions["to_account"] == to_account
                    and existing_transactions["amount"] == amount
                )
                if same_request:
                    logger.info("Duplicate transfer request detected. Returning previous result.")
                    return existing_transactions["message"]

                logger.warning("Idempotency conflict detected.")
                raise IdempotencyConflictError(
                    "Idempotency key already used with a different request."
                    )
        
            # 4. Retrieve account balances
            sender_balance = get_account(from_account,conn)
            receiver_balance = get_account(to_account,conn)

            if sender_balance is None:
                logger.warning("Transfer rejected: sender account not found.")
                raise AccountNotFoundError("Sender account not found.")

            if receiver_balance is None:
                logger.warning("Transfer rejected: receiver account not found.")
                raise AccountNotFoundError("Receiver account not found.")
            
            # 5. Check sufficient balance
            if sender_balance < amount:
                logger.warning("Transfer rejected: insufficient funds.")
                raise InsufficientFundsError("Insufficient funds.")

            # 6. Calculate new balances
            new_sender_balance = sender_balance - amount
            new_receiver_balance = receiver_balance + amount

            # 7. Update sender balance
            if not update_account_balance(from_account, new_sender_balance,conn):
                raise AccountNotFoundError("Sender account not found.")

            # 8. Update receiver balance
            if not update_account_balance(to_account, new_receiver_balance,conn):
                # Restore sender balance if receiver update fails
                raise AccountNotFoundError("Receiver account not found.")

            # 9. Create transaction record
            transaction = {
                "transaction_id": str(uuid4()),
                "idempotency_key": idempotency_key,
                "from_account": from_account,
                "to_account": to_account,
                "amount": amount,
                "status": "SUCCESS",
                "message": "Transfer completed"
            }

            # 10. Save transaction
            
            save_transaction(idempotency_key,transaction,conn)
            logger.info("Transfer completed successfully. Amount: %s", amount)
        return transaction["message"]
    
    except (
    AccountNotFoundError,
    InsufficientFundsError,
    IdempotencyConflictError,
    ValueError,
    TypeError
    ):
        raise

    except Exception:
        logger.exception("Unexpected error during money transfer")
        raise