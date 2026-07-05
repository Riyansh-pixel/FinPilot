# FinPilot

Agentic AI Financial Wellness Platform for banking-focused personal finance insights, built as a hackathon-ready full-stack MVP.

## What It Does

FinPilot analyzes customer transactions, runs a five-agent LangGraph workflow, computes a financial wellness score, and recommends banking products using local product knowledge retrieval.

Agents:
- Spending Intelligence Agent
- Pattern Detection Agent
- Goal Planner Agent
- Product Recommendation Agent
- Engagement Agent

## Stack

- Frontend: Next.js 15, React, TypeScript, Tailwind CSS, shadcn-style UI primitives
- Backend: FastAPI, Pydantic, SQLAlchemy, SQLite
- Agents: LangGraph StateGraph with deterministic fallback logic
- Vector/RAG: ChromaDB when available, TF-IDF fallback over `data/products.json`
- LLM: Gemini API, configurable through environment variables

## Quick Start

```bash
cp .env.example .env
docker-compose up --build
```

Open:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

The app works without a Gemini key using deterministic local agents. Add `GEMINI_API_KEY` to enable Gemini-enhanced summaries.

## Local Development

Backend:

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
$env:PYTHONPATH=".."
uvicorn main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Demo Users

Seeded profiles:
- Young Professional
- Family Person
- Home Buyer

Use the Upload page to import `data/sample_transactions.csv`, or use the seeded data by selecting a demo customer from the dashboard selector.

## API Overview

Base URL: `http://localhost:8000`

- `GET /health` - service health
- `GET /api/users` - demo users
- `GET /api/dashboard/{user_id}` - dashboard metrics, charts, and latest agent run
- `POST /api/transactions/upload?user_id=...` - upload CSV transactions
- `GET /api/transactions/{user_id}` - list transactions
- `POST /api/agents/run/{user_id}` - execute LangGraph workflow
- `GET /api/agents/latest/{user_id}` - retrieve latest agent outputs
- `GET /api/products` - product knowledge base
- `POST /api/chat` - chat grounded in agent outputs and product retrieval

CSV format:

```csv
date,description,category,amount,type
2026-01-01,Salary,Income,60000,credit
2026-01-05,Rent,Housing,15000,debit
```

## Environment

See `.env.example`.

Key values:
- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `DATABASE_URL`
- `FRONTEND_API_URL`
- `NEXT_PUBLIC_API_BASE_URL`

## Project Structure

```text
/frontend      Next.js app
/backend       FastAPI app
/agents        LangGraph financial agents
/data          products, demo users, sample CSV
/vectorstore   local ChromaDB persistence target
```
