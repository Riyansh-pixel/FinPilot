from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TransactionRecord(BaseModel):
    date: str
    description: str
    category: str
    amount: float
    type: str


class SpendingOutput(BaseModel):
    top_categories: List[Dict[str, Any]] = Field(default_factory=list)
    monthly_savings: float = 0
    insights: List[str] = Field(default_factory=list)


class PatternOutput(BaseModel):
    patterns: List[str] = Field(default_factory=list)
    behavior: List[str] = Field(default_factory=list)


class Goal(BaseModel):
    name: str
    target_amount: float
    timeline_months: int


class GoalOutput(BaseModel):
    goals: List[Goal] = Field(default_factory=list)


class ProductRecommendation(BaseModel):
    name: str
    category: str
    reason: str
    confidence: float = 0.75


class ProductOutput(BaseModel):
    recommendations: List[ProductRecommendation] = Field(default_factory=list)


class EngagementOutput(BaseModel):
    notifications: List[str] = Field(default_factory=list)


class FinancialScore(BaseModel):
    score: int
    savings_rate: float
    expense_ratio: float
    emergency_fund_months: float
    goal_progress: float


class AgentState(BaseModel):
    user_id: int
    user_profile: Dict[str, Any] = Field(default_factory=dict)
    transactions: List[TransactionRecord] = Field(default_factory=list)
    spending: Optional[SpendingOutput] = None
    patterns: Optional[PatternOutput] = None
    goals: Optional[GoalOutput] = None
    products: Optional[ProductOutput] = None
    engagement: Optional[EngagementOutput] = None
    financial_score: Optional[FinancialScore] = None

