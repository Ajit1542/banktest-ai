
from pydantic import BaseModel, Field,StrictInt

class TransferRequest(BaseModel):
    amount: StrictInt = Field(..., gt=0, description="The amount to transfer, must be greater than zero.")

class TransferResponse(BaseModel):
    message: str = Field(..., description="A message indicating the result of the transfer operation.")