import uuid
from typing import Literal

from pydantic import BaseModel, Field


class WalletOperationRequest(BaseModel):
    operation_type: Literal["DEPOSIT", "WITHDRAW"]
    amount: int = Field(..., gt=0)


class WalletBalanceResponse(BaseModel):
    wallet_id: uuid.UUID
    balance: int
