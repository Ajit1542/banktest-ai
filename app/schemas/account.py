from pydantic import BaseModel,Field,StrictStr,StrictInt

class AccountBalanceResponse(BaseModel):
    account_id: StrictStr = Field(...,description="Account number for fetching the balance.",examples=["ACC1001"])
    balance: StrictInt = Field(ge=0,description="balance")
