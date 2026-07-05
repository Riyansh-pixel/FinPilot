from __future__ import annotations

from statistics import mean
from typing import Any, Dict, List

from langgraph.graph import END, StateGraph

from .analytics import calculate_financial_score, category_totals, latest_month_metrics, summarize_months
from .models import (
    AgentState,
    EngagementOutput,
    Goal,
    GoalOutput,
    PatternOutput,
    ProductOutput,
    ProductRecommendation,
    SpendingOutput,
)
from .product_rag import ProductRetriever


FAMILY_CATEGORIES = {"Education", "Healthcare", "Insurance", "Childcare", "Groceries"}


def spending_agent(state: AgentState) -> Dict[str, Any]:
    state = AgentState.model_validate(state)
    metrics = latest_month_metrics(state.transactions)
    categories = category_totals(state.transactions)
    top_categories = [{"category": category, "amount": round(amount, 2)} for category, amount in categories[:5]]
    income = metrics["income"]
    expenses = metrics["expenses"]
    savings = metrics["savings"]
    insights: List[str] = []
    if income:
        expense_ratio = expenses / income
        if expense_ratio > 0.8:
            insights.append("Expenses are above 80% of income this month; tighten discretionary categories.")
        elif expense_ratio < 0.6:
            insights.append("Expense ratio is healthy; surplus can be deployed toward goals or investments.")
    if top_categories:
        insights.append(f"Largest spend category is {top_categories[0]['category']} at INR {top_categories[0]['amount']:,.0f}.")
    if savings < 0:
        insights.append("This month has negative savings; review large debits and recurring commitments.")
    return {"spending": SpendingOutput(top_categories=top_categories, monthly_savings=round(savings, 2), insights=insights)}


def pattern_agent(state: AgentState) -> Dict[str, Any]:
    state = AgentState.model_validate(state)
    by_description: Dict[str, List[float]] = {}
    salary_days: List[int] = []
    monthly = summarize_months(state.transactions)
    for txn in state.transactions:
        normalized = txn.description.lower().strip()
        by_description.setdefault(normalized, []).append(txn.amount)
        if txn.type.lower() == "credit" and ("salary" in normalized or txn.category.lower() == "income"):
            salary_days.append(int(txn.date[-2:]))

    patterns: List[str] = []
    for description, amounts in by_description.items():
        if len(amounts) >= 3:
            patterns.append(f"Recurring transaction detected: {description.title()} averaging INR {mean(amounts):,.0f}.")
    if salary_days:
        avg_day = round(mean(salary_days))
        patterns.append(f"Salary cycle appears around day {avg_day} of the month.")

    behavior: List[str] = []
    month_values = list(monthly.values())
    if len(month_values) >= 2:
        last = month_values[-1]["expenses"]
        prev = month_values[-2]["expenses"]
        change = ((last - prev) / prev * 100) if prev else 0
        behavior.append(f"Latest monthly expenses changed by {change:+.1f}% versus previous month.")
    if any(txn.category in FAMILY_CATEGORIES for txn in state.transactions):
        behavior.append("Family-oriented expenses are visible; insurance protection should be reviewed.")
    if any(txn.category.lower() in {"travel", "shopping", "entertainment"} for txn in state.transactions):
        behavior.append("Lifestyle spending is meaningful and can be optimized with budgets or rewards.")

    return {"patterns": PatternOutput(patterns=patterns, behavior=behavior)}


def goal_planner_agent(state: AgentState) -> Dict[str, Any]:
    state = AgentState.model_validate(state)
    metrics = latest_month_metrics(state.transactions)
    surplus = max(metrics["savings"], 0)
    monthly_commitment = max(surplus * 0.45, 2500)
    goals: List[Goal] = []
    emergency_target = max(metrics["expenses"] * 3, 50000)
    goals.append(Goal(name="Build 3-month emergency fund", target_amount=round(emergency_target), timeline_months=max(1, round(emergency_target / monthly_commitment))))
    goals.append(Goal(name="Annual wealth investment plan", target_amount=120000, timeline_months=max(1, round(120000 / monthly_commitment))))
    if state.user_profile.get("persona") == "Home Buyer" or any(txn.category == "Housing" for txn in state.transactions):
        goals.append(Goal(name="Home down payment reserve", target_amount=600000, timeline_months=max(6, round(600000 / monthly_commitment))))
    else:
        goals.append(Goal(name="Vacation and lifestyle fund", target_amount=90000, timeline_months=max(3, round(90000 / monthly_commitment))))
    return {
        "goals": GoalOutput(goals=goals),
        "financial_score": calculate_financial_score(state.transactions, goal_count=len(goals)),
    }


def product_recommendation_agent(state: AgentState) -> Dict[str, Any]:
    state = AgentState.model_validate(state)
    retriever = ProductRetriever()
    metrics = latest_month_metrics(state.transactions)
    monthly = summarize_months(state.transactions)
    idle_savings = sum(max(values["savings"], 0) for values in monthly.values())
    salary = metrics["income"]
    surplus = metrics["savings"]
    categories = {txn.category for txn in state.transactions if txn.type.lower() == "debit"}
    recs: List[ProductRecommendation] = []

    def add_from_search(query: str, reason: str, confidence: float) -> None:
        product = retriever.search(query, limit=1)[0]
        if product["name"] not in {rec.name for rec in recs}:
            recs.append(ProductRecommendation(name=product["name"], category=product["category"], reason=reason, confidence=confidence))

    if idle_savings > 100000:
        add_from_search("fixed deposit idle savings capital protection", "Idle savings exceed INR 100,000, making a fixed deposit suitable for secure parking.", 0.91)
    if surplus > 5000:
        add_from_search("SIP monthly surplus investment wealth creation", "Monthly surplus is above INR 5,000, so SIP investing can automate goal funding.", 0.88)
    if salary > 50000:
        add_from_search("premium credit card salary rewards", "Salary income is above INR 50,000, matching premium card eligibility and rewards potential.", 0.82)
    if categories.intersection(FAMILY_CATEGORIES):
        add_from_search("insurance family expenses dependents protection", "Family expenses were detected, so protection coverage should be evaluated.", 0.86)
    if not recs:
        add_from_search("recurring deposit monthly discipline savings", "A recurring deposit can help establish consistent low-risk savings.", 0.72)

    return {"products": ProductOutput(recommendations=recs)}


def engagement_agent(state: AgentState) -> Dict[str, Any]:
    state = AgentState.model_validate(state)
    notifications: List[str] = []
    score = state.financial_score.score if state.financial_score else 0
    savings = state.spending.monthly_savings if state.spending else 0
    if score >= 75:
        notifications.append(f"Your wellness score is {score}/100. You are ready to automate more of your surplus into goals.")
    elif score >= 50:
        notifications.append(f"Your wellness score is {score}/100. A small budget reset can improve next month's score.")
    else:
        notifications.append(f"Your wellness score is {score}/100. Start with emergency savings and reduce high-frequency debits.")
    notifications.append(f"Monthly savings currently stand at INR {savings:,.0f}. Review goals before the next salary cycle.")
    if state.products and state.products.recommendations:
        top = state.products.recommendations[0]
        notifications.append(f"Recommended next action: explore {top.name} because {top.reason}")
    return {"engagement": EngagementOutput(notifications=notifications)}


def build_workflow():
    graph = StateGraph(AgentState)
    graph.add_node("spending_agent", spending_agent)
    graph.add_node("pattern_agent", pattern_agent)
    graph.add_node("goal_planner_agent", goal_planner_agent)
    graph.add_node("product_recommendation_agent", product_recommendation_agent)
    graph.add_node("engagement_agent", engagement_agent)
    graph.set_entry_point("spending_agent")
    graph.add_edge("spending_agent", "pattern_agent")
    graph.add_edge("pattern_agent", "goal_planner_agent")
    graph.add_edge("goal_planner_agent", "product_recommendation_agent")
    graph.add_edge("product_recommendation_agent", "engagement_agent")
    graph.add_edge("engagement_agent", END)
    return graph.compile()


def run_finpilot_agents(state: AgentState) -> AgentState:
    app = build_workflow()
    result: Any = app.invoke(state)
    if isinstance(result, AgentState):
        return result
    return AgentState.model_validate(result)
