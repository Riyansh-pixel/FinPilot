from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
from statistics import mean
from typing import Dict, Iterable, List, Tuple

from .models import FinancialScore, TransactionRecord


def month_key(date_value: str) -> str:
    return datetime.fromisoformat(date_value).strftime("%Y-%m")


def summarize_months(transactions: Iterable[TransactionRecord]) -> Dict[str, Dict[str, float]]:
    months: Dict[str, Dict[str, float]] = defaultdict(lambda: {"income": 0.0, "expenses": 0.0})
    for txn in transactions:
        key = month_key(txn.date)
        if txn.type.lower() == "credit":
            months[key]["income"] += txn.amount
        else:
            months[key]["expenses"] += txn.amount
    for values in months.values():
        values["savings"] = values["income"] - values["expenses"]
    return dict(sorted(months.items()))


def latest_month_metrics(transactions: List[TransactionRecord]) -> Dict[str, float]:
    monthly = summarize_months(transactions)
    if not monthly:
        return {"income": 0.0, "expenses": 0.0, "savings": 0.0}
    return monthly[sorted(monthly.keys())[-1]]


def category_totals(transactions: Iterable[TransactionRecord]) -> List[Tuple[str, float]]:
    totals: Counter[str] = Counter()
    for txn in transactions:
        if txn.type.lower() == "debit":
            totals[txn.category] += txn.amount
    return totals.most_common()


def calculate_financial_score(transactions: List[TransactionRecord], goal_count: int = 0) -> FinancialScore:
    metrics = latest_month_metrics(transactions)
    income = metrics["income"]
    expenses = metrics["expenses"]
    savings = metrics["savings"]
    savings_rate = savings / income if income else 0
    expense_ratio = expenses / income if income else 1
    monthly = summarize_months(transactions)
    total_savings = sum(max(values["savings"], 0) for values in monthly.values())
    avg_expenses = mean([values["expenses"] for values in monthly.values()]) if monthly else 0
    emergency_fund_months = total_savings / avg_expenses if avg_expenses else 0
    goal_progress = min(goal_count / 3, 1)

    score = 0
    score += min(max(savings_rate, 0), 0.4) / 0.4 * 35
    score += max(0, 1 - min(expense_ratio, 1)) * 25
    score += min(emergency_fund_months / 6, 1) * 25
    score += goal_progress * 15

    return FinancialScore(
        score=max(0, min(100, round(score))),
        savings_rate=round(savings_rate, 3),
        expense_ratio=round(expense_ratio, 3),
        emergency_fund_months=round(emergency_fund_months, 2),
        goal_progress=round(goal_progress, 2),
    )

