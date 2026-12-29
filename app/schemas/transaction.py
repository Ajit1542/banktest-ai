from pydantic import BaseModel, Field
from typing import Literal




class TransactionHistoryItem(BaseModel):
    transaction_id: str = Field(..., description="Unique identifier for the transaction")
    from_account: str = Field(..., description="Source account ID")
    to_account: str = Field(..., description="Destination account ID")
    amount: int = Field(..., gt=0, description="Transaction amount")
    type: Literal["DEBIT", "CREDIT"] = Field(...,description="Transaction type")
    status: str = Field(..., description="Current status of the transaction")
    message: str = Field(..., description="Human-readable status or description message")


class TransactionHistoryResponse(BaseModel):
    account_id: str = Field(..., description="Account ID whose history was requested")
    transactions: list[TransactionHistoryItem] = Field(
        default_factory=list,
        description="List of transactions for the account",
    )
