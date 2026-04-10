import uuid

from sqlalchemy import insert, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Wallet


class WalletNotFoundError(Exception):
    pass


class InsufficientFundsError(Exception):
    pass


async def get_wallet_balance(session: AsyncSession, wallet_id: uuid.UUID) -> int:
    wallet = await session.get(Wallet, wallet_id)
    if wallet is None:
        raise WalletNotFoundError()
    return wallet.balance


async def apply_wallet_operation(
    session: AsyncSession,
    wallet_id: uuid.UUID,
    operation_type: str,
    amount: int,
) -> int:
    if operation_type == "DEPOSIT":
        for attempt in range(3):
            try:
                async with session.begin():
                    updated = await session.execute(
                        update(Wallet)
                        .where(Wallet.id == wallet_id)
                        .values(balance=Wallet.balance + amount)
                        .returning(Wallet.balance)
                    )
                    new_balance = updated.scalar_one_or_none()
                    if new_balance is not None:
                        return new_balance

                    await session.execute(
                        insert(Wallet).values(id=wallet_id, balance=amount)
                    )
                    return amount
            except IntegrityError:
                await session.rollback()
                if attempt == 2:
                    raise
        raise RuntimeError("Deposit failed after retries")

    if operation_type == "WITHDRAW":
        async with session.begin():
            updated = await session.execute(
                update(Wallet)
                .where(Wallet.id == wallet_id, Wallet.balance >= amount)
                .values(balance=Wallet.balance - amount)
                .returning(Wallet.balance)
            )
            new_balance = updated.scalar_one_or_none()
            if new_balance is not None:
                return new_balance

            exists = await session.execute(
                select(Wallet.id).where(Wallet.id == wallet_id)
            )
            if exists.scalar_one_or_none() is None:
                raise WalletNotFoundError()
            raise InsufficientFundsError()

    raise ValueError("Unsupported operation type")
