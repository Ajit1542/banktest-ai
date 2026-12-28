from fastapi import FastAPI,HTTPException
from app.schemas.transfer import TransferRequest, TransferResponse
from app.schemas.account import AccountBalanceResponse
from app.services.banking import (
    transfer_money,
    AccountNotFoundError
)
from app.services.accounts import get_account_balance




app = FastAPI(title="Banking APP")

@app.get("/")
def root():
    return {"message": "Welcome to the Banking API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/transfer", response_model=TransferResponse)
def transfer_money_endpoint(request: TransferRequest):
    try:
        result_message = transfer_money(
            from_account= request.from_account,
            to_account= request.to_account,
            amount= request.amount,
            idempotency_key= request.idempotency_key
        )

        if result_message == "Transfer failed":
            raise HTTPException(status_code=400, detail=result_message)

        return TransferResponse(message=result_message)

    except TimeoutError as e:
        raise HTTPException(status_code=504, detail=str(e))

    except ConnectionError as e:
        raise HTTPException(status_code=503, detail=str(e))
    
    except AccountNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@app.get("/accounts/{account_id}/balance", response_model=AccountBalanceResponse)
def get_account_balance_endpoint(account_id:str):
    try:
        balance = get_account_balance(account_id=account_id)
        return AccountBalanceResponse(account_id=account_id,balance=balance)
    except ValueError as e:
        raise HTTPException(status_code=404,detail=str(e))
