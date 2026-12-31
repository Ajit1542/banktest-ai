
from fastapi import APIRouter, HTTPException

from app.schemas.transfer import TransferRequest, TransferResponse
from app.services.banking import (
    transfer_money,
    AccountNotFoundError
)

router = APIRouter(tags=["Banking"])


@router.post("/transfer", response_model=TransferResponse)
def transfer_money_endpoint(request: TransferRequest):
    try:
        result_message = transfer_money(
            from_account=request.from_account,
            to_account=request.to_account,
            amount=request.amount,
            idempotency_key=request.idempotency_key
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
