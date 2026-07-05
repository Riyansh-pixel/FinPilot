from __future__ import annotations

import csv
import io
import json
from datetime import date
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from agents.analytics import category_totals, latest_month_metrics, summarize_months
from agents.models import AgentState, TransactionRecord
from agents.product_rag import ProductRetriever
from agents.workflow import run_finpilot_agents
from llm import gemini_completion
from models import AgentRun, Transaction, User
from schemas import AgentRunOut


def transaction_to_record(txn: Transaction) -> TransactionRecord:
    return TransactionRecord(
        date=txn.date.isoformat(),
        description=txn.description,
        category=txn.category,
        amount=txn.amount,
        type=txn.type,
    )


def parse_csv_upload(content: bytes, user_id: int) -> List[Transaction]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    required = {"date", "description", "category", "amount", "type"}
    if set(reader.fieldnames or []) < required:
        raise ValueError("CSV must include date,description,category,amount,type columns")
    transactions = []
    for row in reader:
        transactions.append(
            Transaction(
                user_id=user_id,
                date=date.fromisoformat(row["date"]),
                description=row["description"].strip(),
                category=row["category"].strip(),
                amount=float(row["amount"]),
                type=row["type"].strip().lower(),
            )
        )
    return transactions


def build_dashboard(db: Session, user: User) -> Dict[str, Any]:
    txns = db.query(Transaction).filter(Transaction.user_id == user.id).order_by(Transaction.date).all()
    records = [transaction_to_record(txn) for txn in txns]
    metrics = latest_month_metrics(records)
    trend = [
        {"month": month, "income": values["income"], "expenses": values["expenses"], "savings": values["savings"]}
        for month, values in summarize_months(records).items()
    ]
    breakdown = [{"category": category, "amount": amount} for category, amount in category_totals(records)]
    latest = latest_agent_run(db, user.id)
    score = latest.financial_score if latest else {"score": 0, "savings_rate": 0, "expense_ratio": 0, "emergency_fund_months": 0, "goal_progress": 0}
    return {
        "user": user,
        "monthly_income": metrics["income"],
        "monthly_expenses": metrics["expenses"],
        "savings": metrics["savings"],
        "spending_breakdown": breakdown,
        "monthly_trend": trend,
        "financial_score": score,
        "latest_agent_run": latest,
    }


def run_and_store_agents(db: Session, user: User) -> AgentRunOut:
    txns = db.query(Transaction).filter(Transaction.user_id == user.id).order_by(Transaction.date).all()
    state = AgentState(
        user_id=user.id,
        user_profile={"name": user.name, "persona": user.persona, "age": user.age, "city": user.city},
        transactions=[transaction_to_record(txn) for txn in txns],
    )
    result = run_finpilot_agents(state)
    run = AgentRun(
        user_id=user.id,
        spending_json=result.spending.model_dump_json() if result.spending else "{}",
        patterns_json=result.patterns.model_dump_json() if result.patterns else "{}",
        goals_json=result.goals.model_dump_json() if result.goals else "{}",
        products_json=result.products.model_dump_json() if result.products else "{}",
        engagement_json=result.engagement.model_dump_json() if result.engagement else "{}",
        score_json=result.financial_score.model_dump_json() if result.financial_score else "{}",
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return serialize_agent_run(run)


def latest_agent_run(db: Session, user_id: int) -> AgentRunOut | None:
    run = db.query(AgentRun).filter(AgentRun.user_id == user_id).order_by(AgentRun.created_at.desc()).first()
    return serialize_agent_run(run) if run else None


def serialize_agent_run(run: AgentRun) -> AgentRunOut:
    return AgentRunOut(
        id=run.id,
        user_id=run.user_id,
        created_at=run.created_at,
        spending=json.loads(run.spending_json),
        patterns=json.loads(run.patterns_json),
        goals=json.loads(run.goals_json),
        products=json.loads(run.products_json),
        engagement=json.loads(run.engagement_json),
        financial_score=json.loads(run.score_json),
    )


def answer_chat(db: Session, user: User, message: str) -> Dict[str, Any]:
    latest = latest_agent_run(db, user.id) or run_and_store_agents(db, user)
    retriever = ProductRetriever()
    products = retriever.search(message, limit=3)
    lower = message.lower()
    parts: List[str] = []
    if "spend" in lower or "month" in lower:
        spending = latest.spending
        parts.append(f"This month your savings are INR {spending.get('monthly_savings', 0):,.0f}.")
        if spending.get("top_categories"):
            top = spending["top_categories"][0]
            parts.append(f"Your highest spend category is {top['category']} at INR {top['amount']:,.0f}.")
    if "goal" in lower:
        goals = latest.goals.get("goals", [])
        if goals:
            parts.append("Recommended goals: " + "; ".join(f"{goal['name']} in {goal['timeline_months']} months" for goal in goals[:3]) + ".")
    if "product" in lower or "best" in lower:
        recs = latest.products.get("recommendations", [])
        if recs:
            parts.append(f"Best matched product: {recs[0]['name']}. {recs[0]['reason']}")
    if "save" in lower or "saving" in lower:
        insights = latest.spending.get("insights", [])
        parts.extend(insights[:2])
        parts.append("Set an automatic transfer after salary credit and cap the largest discretionary category.")
    if not parts:
        score = latest.financial_score.get("score", 0)
        parts.append(f"Your current financial wellness score is {score}/100.")
        if latest.engagement.get("notifications"):
            parts.append(latest.engagement["notifications"][0])
    deterministic_answer = " ".join(parts)
    prompt = (
        "You are FinPilot, a concise banking financial wellness assistant. "
        "Use only the provided context. Do not invent transactions. "
        f"Customer: {user.name}, persona: {user.persona}. "
        f"Question: {message}. "
        f"Agent context: {json.dumps(latest.model_dump(), default=str)}. "
        f"Relevant products: {json.dumps(products)}. "
        f"Draft answer: {deterministic_answer}. "
        "Return a helpful answer in 4 sentences or fewer."
    )
    answer = gemini_completion(prompt) or deterministic_answer
    return {"answer": answer, "sources": products, "agent_context": latest.model_dump()}
