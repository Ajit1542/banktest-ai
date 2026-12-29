from pydantic import BaseModel,Field,StrictStr,StrictInt

class AccountBalanceResponse(BaseModel):
    account_id: StrictStr = Field(...,description="Account number for fetching the balance.",examples=["ACC1001"])
    balance: StrictInt = Field(ge=0,description="balance")

class OpenAccountRequest(BaseModel):
    account_id: StrictStr = Field(..., min_length=1,description="Account number for opening new account.",examples=["ACC1001"])
    initial_balance: StrictInt = Field(...,ge=0,description="initial balance for opening new account")

class OpenAccountResponse(BaseModel):
    account_id: StrictStr = Field(...,description="Account number for fetching the balance.",examples=["ACC1001"])
    balance: StrictInt = Field(ge=0,description="balance")
    message: str 

