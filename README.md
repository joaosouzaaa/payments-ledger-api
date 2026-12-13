# Payments Ledger API

[![CI](https://github.com/joaosouzaaa/payments-ledger-api/actions/workflows/ci.yml/badge.svg)](https://github.com/joaosouzaaa/payments-ledger-api/actions/workflows/ci.yml)

A payments ledger built with FastAPI, async SQLAlchemy 2.0 and PostgreSQL.
Uses synthetic data only.

> Work in progress. Status: savings accounts (create, get, close, paged list),
> double-entry transactions with balances and overdraft protection,
> structured logging with request IDs, and an append-only audit log.
> Next: idempotency keys and reversals.

## Run

```powershell
docker compose up --build
```

API docs: http://localhost:8000/docs

## Funding an account

Accounts start at zero and cannot go below minus their `overdraft_limit` (0.00 by default), so
money enters the ledger through the built-in `External` account
(`00000000-0000-0000-0000-000000000001`, type `external`), which has no limit and can't be closed.
A deposit of 100.00 into an account is a debit on `External` and a credit on that account:

```json
POST /api/v1/transactions
{
  "description": "Initial deposit",
  "entries": [
    { "account_id": "00000000-0000-0000-0000-000000000001", "direction": "debit", "amount": "100.00" },
    { "account_id": "<account id>", "direction": "credit", "amount": "100.00" }
  ]
}
```

Amounts are decimals with at most 2 places and are returned as strings.

## Lint and type-check

```powershell
docker compose run --rm api sh -c "uv sync --group dev && ruff check src && mypy src"
```

## License

[MIT](LICENSE)
