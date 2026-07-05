from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path
from typing import Iterable

from sqlalchemy.orm import Session

from models import Transaction, User


DEMO_USERS_PATH = Path(os.getenv("DEMO_USERS_PATH", "../data/demo_users.json"))


def seed_database(db: Session) -> None:
    if db.query(User).count() > 0:
        return
    with DEMO_USERS_PATH.open("r", encoding="utf-8") as handle:
        users = json.load(handle)
    for user_data in users:
        user = User(**user_data)
        db.add(user)
    db.commit()
    for user in db.query(User).all():
        db.add_all(_transactions_for_persona(user.id, user.persona))
    db.commit()


def _transactions_for_persona(user_id: int, persona: str) -> Iterable[Transaction]:
    profiles = {
        "Young Professional": {
            "salary": 72000,
            "rent": 18000,
            "food": 9000,
            "transport": 2500,
            "lifestyle": 8500,
            "investment": 9000,
        },
        "Family Person": {
            "salary": 118000,
            "rent": 28000,
            "food": 22000,
            "transport": 7000,
            "lifestyle": 10000,
            "investment": 14000,
            "education": 16000,
            "insurance": 8500,
        },
        "Home Buyer": {
            "salary": 95000,
            "rent": 26000,
            "food": 13000,
            "transport": 5000,
            "lifestyle": 7000,
            "investment": 18000,
            "home": 25000,
        },
    }
    p = profiles[persona]
    rows = []
    for month in [1, 2, 3, 4, 5, 6]:
        rows.extend(
            [
                _txn(user_id, month, 1, "Salary", "Income", p["salary"], "credit"),
                _txn(user_id, month, 5, "Rent", "Housing", p["rent"], "debit"),
                _txn(user_id, month, 6, "Groceries", "Groceries", p["food"] + month * 350, "debit"),
                _txn(user_id, month, 8, "Fuel and Metro", "Transport", p["transport"] + month * 80, "debit"),
                _txn(user_id, month, 12, "Dining and Shopping", "Shopping", p["lifestyle"] + month * 450, "debit"),
                _txn(user_id, month, 15, "SIP Investment", "Investment", p["investment"], "debit"),
                _txn(user_id, month, 25, "Electricity and Mobile", "Utilities", 4200 + month * 90, "debit"),
            ]
        )
        if persona == "Family Person":
            rows.append(_txn(user_id, month, 10, "School Fees", "Education", p["education"], "debit"))
            rows.append(_txn(user_id, month, 18, "Family Health Cover", "Insurance", p["insurance"], "debit"))
        if persona == "Home Buyer":
            rows.append(_txn(user_id, month, 20, "Home Down Payment Fund", "Housing", p["home"], "debit"))
    return rows


def _txn(user_id: int, month: int, day: int, description: str, category: str, amount: float, txn_type: str) -> Transaction:
    return Transaction(
        user_id=user_id,
        date=date(2026, month, day),
        description=description,
        category=category,
        amount=float(amount),
        type=txn_type,
    )

