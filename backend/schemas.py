from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List

from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    name: str
    persona: str
    age: int
    city: str

    model_config = {"from_attributes": True}


class TransactionOut(BaseModel):
    id: int
    user_id: int
    date: date
    description: str
    category: str
    amount: float
    type: str

    model_config = {"from_attributes": True}


class AgentRunOut(BaseModel):
    id: int
    user_id: int
    created_at: datetime
    spending: Dict[str, Any]
    patterns: Dict[str, Any]
    goals: Dict[str, Any]
    products: Dict[str, Any]
    engagement: Dict[str, Any]
    financial_score: Dict[str, Any]


class DashboardOut(BaseModel):
    user: UserOut
    monthly_income: float
    monthly_expenses: float
    savings: float
    spending_breakdown: List[Dict[str, Any]]
    monthly_trend: List[Dict[str, Any]]
    financial_score: Dict[str, Any]
    latest_agent_run: AgentRunOut | None = None


class ChatRequest(BaseModel):
    user_id: int
    message: str


class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    agent_context: Dict[str, Any]

