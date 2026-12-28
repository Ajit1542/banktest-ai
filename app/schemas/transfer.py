
from pydantic import BaseModel, Field,StrictInt, StrictStr

class TransferRequest(BaseModel):
    idempotency_key: StrictStr = Field(...,min_length=6, description="A unique key to ensure idempotency of the transfer request.")
    amount: StrictInt = Field(..., gt=0, description="The amount to transfer, must be greater than zero.")

class TransferResponse(BaseModel):
    message: str = Field(..., description="A message indicating the result of the transfer operation.")