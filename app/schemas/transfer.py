from pydantic import BaseModel, Field, StrictInt, StrictStr

class TransferRequest(BaseModel):
    idempotency_key: StrictStr = Field(
        ...,
        min_length=1,
        description="Unique key to prevent duplicate transfers."
    )
    from_account: StrictStr = Field(
        ...,
        min_length=1,
        description="Sender account ID."
    )
    to_account: StrictStr = Field(
        ...,
        min_length=1,
        description="Receiver account ID."
    )
    amount: StrictInt = Field(
        ...,
        gt=0,
        description="Transfer amount must be greater than zero."
    )

class TransferResponse(BaseModel):
    message: str = Field(
        ...,
        description="Transfer operation result."
    )