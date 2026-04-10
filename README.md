# Wallet Service (Test Task)

REST API service for wallet balance operations.

## Stack

- Python 3.11
- FastAPI
- SQLAlchemy (async)
- PostgreSQL
- Alembic
- Pytest
- Docker / Docker Compose

## Implemented Endpoints

### 1) Change wallet balance

`POST /api/v1/wallets/{WALLET_UUID}/operation`

Request body:

```json
{
  "operation_type": "DEPOSIT",
  "amount": 1000
}
```

`operation_type` supports:
- `DEPOSIT`
- `WITHDRAW`

### 2) Get wallet balance

`GET /api/v1/wallets/{WALLET_UUID}`

Response:

```json
{
  "wallet_id": "11111111-1111-1111-1111-111111111111",
  "balance": 1000
}
```

## Concurrency Notes

Balance updates are implemented with atomic SQL statements (`UPDATE ... RETURNING`) inside transactions.
This prevents lost updates on parallel requests to the same wallet.

## Run with Docker (required)

```bash
docker compose up --build
```

After startup:
- API docs: `http://localhost:8000/docs`
- Service: `http://localhost:8000`

Stop:

```bash
docker compose down
```

## Run Tests

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

## Migrations

Migrations are applied automatically on container startup:

```bash
alembic upgrade head
```

## Project Structure

```text
app/
  api/
    wallets.py
  crud.py
  database.py
  main.py
  models.py
  schemas.py
migrations/
tests/
docker-compose.yml
Dockerfile
requirements.txt
alembic.ini
```

## RU Quick Start

- Запуск: `docker compose up --build`
- Swagger: `http://localhost:8000/docs`
- Проверка тестов: `python -m pytest -q`
- Остановка: `docker compose down`
