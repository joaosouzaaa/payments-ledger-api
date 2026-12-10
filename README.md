# Payments Ledger API

[![CI](https://github.com/joaosouzaaa/payments-ledger-api/actions/workflows/ci.yml/badge.svg)](https://github.com/joaosouzaaa/payments-ledger-api/actions/workflows/ci.yml)

A payments ledger built with FastAPI, async SQLAlchemy 2.0 and PostgreSQL.
Uses synthetic data only.

> Work in progress. Status: savings accounts (create, get, close, paged list),
> structured logging with request IDs, and an append-only audit log.
> Next: transactions, entries, idempotency, reversals.

## Run

```powershell
docker compose up --build
```

API docs: http://localhost:8000/docs

## Lint and type-check

```powershell
docker compose run --rm api sh -c "uv sync --group dev && ruff check src && mypy src"
```

## License

[MIT](LICENSE)
