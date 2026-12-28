from fastapi import FastAPI,HTTPException
from app.schemas.transfer import TransferRequest, TransferResponse
from app.services.banking import transfer_money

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
        result_message = transfer_money(request.amount, request.idempotency_key)

        if result_message == "Transfer failed":
            raise HTTPException(status_code=400, detail=result_message)

        return TransferResponse(message=result_message)

    except TimeoutError as e:
        raise HTTPException(status_code=504, detail=str(e))

    except ConnectionError as e:
        raise HTTPException(status_code=503, detail=str(e))
    
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))