import asyncio
import uuid

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_deposit_and_get_balance(client: AsyncClient) -> None:
    wallet_id = uuid.uuid4()

    response = await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": 1000},
    )
    assert response.status_code == 200
    assert response.json()["balance"] == 1000

    response = await client.get(f"/api/v1/wallets/{wallet_id}")
    assert response.status_code == 200
    assert response.json()["balance"] == 1000


@pytest.mark.asyncio
async def test_withdraw_success(client: AsyncClient) -> None:
    wallet_id = uuid.uuid4()
    await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": 1000},
    )

    response = await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "WITHDRAW", "amount": 400},
    )
    assert response.status_code == 200
    assert response.json()["balance"] == 600


@pytest.mark.asyncio
async def test_withdraw_insufficient_funds(client: AsyncClient) -> None:
    wallet_id = uuid.uuid4()
    await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "DEPOSIT", "amount": 100},
    )

    response = await client.post(
        f"/api/v1/wallets/{wallet_id}/operation",
        json={"operation_type": "WITHDRAW", "amount": 200},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Insufficient funds"


@pytest.mark.asyncio
async def test_concurrent_deposits(client: AsyncClient) -> None:
    wallet_id = uuid.uuid4()
    deposits_count = 25
    amount = 10

    tasks = [
        client.post(
            f"/api/v1/wallets/{wallet_id}/operation",
            json={"operation_type": "DEPOSIT", "amount": amount},
        )
        for _ in range(deposits_count)
    ]
    responses = await asyncio.gather(*tasks)
    assert all(response.status_code == 200 for response in responses)

    balance_response = await client.get(f"/api/v1/wallets/{wallet_id}")
    assert balance_response.status_code == 200
    assert balance_response.json()["balance"] == deposits_count * amount
