# FinPilot API Documentation

## Health

`GET /health`

Returns API status.

## Users

`GET /api/users`

Returns seeded demo customers.

## Dashboard

`GET /api/dashboard/{user_id}`

Returns monthly income, expenses, savings, spending breakdown, cashflow trend, financial wellness score, and latest agent run.

## Transactions

`GET /api/transactions/{user_id}`

Lists transactions for a user.

`POST /api/transactions/upload?user_id={id}`

Multipart upload field: `file`

CSV columns:

```csv
date,description,category,amount,type
2026-01-01,Salary,Income,60000,credit
```

## Agents

`POST /api/agents/run/{user_id}`

Runs the LangGraph workflow:

```text
Spending Agent -> Pattern Agent -> Goal Planner -> Product Recommendation -> Engagement Agent
```

`GET /api/agents/latest/{user_id}`

Returns the latest persisted agent outputs.

## Products

`GET /api/products`

Returns `data/products.json`.

## Chat

`POST /api/chat`

Request:

```json
{
  "user_id": 1,
  "message": "Which product is best for me?"
}
```

Response includes the assistant answer, retrieved product sources, and all agent context.
