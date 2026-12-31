
from fastapi import APIRouter, HTTPException

from app.schemas.account import (
    AccountBalanceResponse,
    OpenAccountRequest,
    OpenAccountResponse
)
from app.schemas.transaction import TransactionHistoryResponse

from app.repositories.account_repository import AccountAlreadyExistsError

from app.services.accounts import (
    get_account_balance,
    get_account_transaction_history,
    open_account
)

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.post("", response_model=OpenAccountResponse, status_code=201)
def open_account_endpoint(request: OpenAccountRequest):
    try:
        result = open_account(
            account_id=request.account_id,
            initial_balance=request.initial_balance
        )

        return OpenAccountResponse(
            account_id=request.account_id,
            balance=request.initial_balance,
            message=result
        )

    except AccountAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/{account_id}/balance", response_model=AccountBalanceResponse)
def get_account_balance_endpoint(account_id: str):
    try:
        balance = get_account_balance(account_id=account_id)

        return AccountBalanceResponse(
            account_id=account_id,
            balance=balance
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get(
    "/{account_id}/transactions",
    response_model=TransactionHistoryResponse
)
def get_account_transaction_history_endpoint(account_id: str):
    try:
        transaction_history = get_account_transaction_history(account_id)

        return TransactionHistoryResponse(
            account_id=account_id,
            transactions=transaction_history
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
