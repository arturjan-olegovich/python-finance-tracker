from calendar import monthrange
from datetime import datetime, time
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Budget, Transaction, Account, Category, Currency, User
from schemas import BudgetData, BudgetResponse
from crud import get_owned, save_record, delete_record


router = APIRouter(
    prefix="/api/budgets",
    tags=["Бюджеты"]
)


def validate_budget(data, db, user_id):
    category = get_owned(
        db, Category, data.category_id, user_id
    )

    if category.category_type_id != 2:
        raise HTTPException(
            status_code=422,
            detail="Бюджет устанавливается только для категории расходов"
        )

    if db.get(Currency, data.currency_id) is None:
        raise HTTPException(
            status_code=422,
            detail="Валюта не найдена"
        )

    last_day = monthrange(
        data.period_start.year,
        data.period_start.month
    )[1]

    expected_end = data.period_start.replace(day=last_day)

    if data.period_start.day != 1 or data.period_end != expected_end:
        raise HTTPException(
            status_code=422,
            detail="Период бюджета должен составлять календарный месяц"
        )


def budget_response(budget, db):
    query = select(
        func.coalesce(func.sum(Transaction.amount), 0)
    ).join(
        Account,
        Transaction.account_id == Account.id
    ).where(
        Transaction.user_id == budget.user_id,
        Transaction.transaction_type_id == 2,
        Transaction.category_id == budget.category_id,
        Account.currency_id == budget.currency_id,
        Transaction.date >= datetime.combine(
            budget.period_start, time.min
        ),
        Transaction.date <= datetime.combine(
            budget.period_end, time.max
        )
    )

    spent = Decimal(db.scalar(query) or 0)
    remaining = budget.amount_limit - spent

    return BudgetResponse(
        id=budget.id,
        user_id=budget.user_id,
        category_id=budget.category_id,
        currency_id=budget.currency_id,
        period_start=budget.period_start,
        period_end=budget.period_end,
        amount_limit=budget.amount_limit,
        category=budget.category,
        currency=budget.currency,
        spent=spent,
        remaining=remaining
    )


@router.get("", response_model=list[BudgetResponse])
def get_budgets(
    q: str | None = None,
    sort: Literal["asc", "desc"] = "desc",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query = select(Budget).where(
        Budget.user_id == user.id
    )

    if q:
        query = query.where(
            Budget.category.has(
                Category.name.contains(q, autoescape=True)
            )
        )

    if sort == "asc":
        query = query.order_by(Budget.period_start.asc(), Budget.id)
    else:
        query = query.order_by(Budget.period_start.desc(), Budget.id)

    budgets = db.scalars(query).all()

    return [
        budget_response(budget, db)
        for budget in budgets
    ]


@router.get("/{budget_id}", response_model=BudgetResponse)
def get_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    budget = get_owned(db, Budget, budget_id, user.id)

    return budget_response(budget, db)


@router.post("", response_model=BudgetResponse, status_code=201)
def create_budget(
    data: BudgetData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    validate_budget(data, db, user.id)

    budget = Budget(
        **data.model_dump(),
        user_id=user.id
    )

    save_record(db, budget)

    return budget_response(budget, db)


@router.put("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    data: BudgetData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    budget = get_owned(db, Budget, budget_id, user.id)

    validate_budget(data, db, user.id)

    for field, value in data.model_dump().items():
        setattr(budget, field, value)

    save_record(db, budget)

    return budget_response(budget, db)


@router.delete("/{budget_id}")
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    budget = get_owned(db, Budget, budget_id, user.id)

    return delete_record(db, budget)
