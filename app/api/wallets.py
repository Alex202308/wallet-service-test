import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import (
    InsufficientFundsError,
    WalletNotFoundError,
    apply_wallet_operation,
    get_wallet_balance,
)
from app.database import get_db_session
from app.schemas import WalletBalanceResponse, WalletOperationRequest

router = APIRouter(prefix="/api/v1/wallets", tags=["wallets"])


@router.post("/{wallet_id}/operation", response_model=WalletBalanceResponse)
async def wallet_operation(
    wallet_id: uuid.UUID,
    payload: WalletOperationRequest,
    session: AsyncSession = Depends(get_db_session),
) -> WalletBalanceResponse:
    try:
        balance = await apply_wallet_operation(
            session=session,
            wallet_id=wallet_id,
            operation_type=payload.operation_type,
            amount=payload.amount,
        )
    except WalletNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Wallet not found") from exc
    except InsufficientFundsError as exc:
        raise HTTPException(status_code=400, detail="Insufficient funds") from exc

    return WalletBalanceResponse(wallet_id=wallet_id, balance=balance)


@router.get("/{wallet_id}", response_model=WalletBalanceResponse)
async def get_wallet(
    wallet_id: uuid.UUID,
    session: AsyncSession = Depends(get_db_session),
) -> WalletBalanceResponse:
    try:
        balance = await get_wallet_balance(session=session, wallet_id=wallet_id)
    except WalletNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Wallet not found") from exc

    return WalletBalanceResponse(wallet_id=wallet_id, balance=balance)
