from datetime import date, datetime, time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import User
from schemas import ExpenseReport, MonthlyReport, BalanceReport


router = APIRouter(
    prefix="/api/reports",
    tags=["Отчёты"]
)


def period_params(date_from, date_to, user_id):
    if date_from > date_to:
        raise HTTPException(
            status_code=422,
            detail="Некорректный диапазон дат"
        )

    return {
        "user_id": user_id,
        "date_from": datetime.combine(date_from, time.min),
        "date_to": datetime.combine(date_to, time.max)
    }


@router.get("/expenses", response_model=list[ExpenseReport])
def expenses_report(
    date_from: date,
    date_to: date,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query = text("""
        SELECT
            c.id AS category_id,
            c.name AS category,
            cur.code AS currency,
            SUM(t.amount) AS total
        FROM transactions t
        JOIN categories c
            ON c.id = t.category_id
            AND c.user_id = t.user_id
        JOIN accounts a
            ON a.id = t.account_id
            AND a.user_id = t.user_id
        JOIN currencies cur ON cur.id = a.currency_id
        WHERE t.user_id = :user_id
            AND t.transaction_type_id = 2
            AND t.date BETWEEN :date_from AND :date_to
        GROUP BY c.id, c.name, cur.id, cur.code
        ORDER BY cur.code, total DESC
    """)

    rows = db.execute(
        query,
        period_params(date_from, date_to, user.id)
    ).mappings().all()

    return [dict(row) for row in rows]


@router.get("/monthly", response_model=list[MonthlyReport])
def monthly_report(
    date_from: date,
    date_to: date,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query = text("""
        SELECT
            CONCAT(
                YEAR(t.date), '-',
                LPAD(MONTH(t.date), 2, '0')
            ) AS month,

            cur.code AS currency,

            SUM(
                CASE
                    WHEN t.transaction_type_id = 1
                    THEN t.amount
                    ELSE 0
                END
            ) AS income,

            SUM(
                CASE
                    WHEN t.transaction_type_id = 2
                    THEN t.amount
                    ELSE 0
                END
            ) AS expense

        FROM transactions t
        JOIN accounts a
            ON a.id = t.account_id
            AND a.user_id = t.user_id
        JOIN currencies cur ON cur.id = a.currency_id

        WHERE t.user_id = :user_id
            AND t.transaction_type_id IN (1, 2)
            AND t.date BETWEEN :date_from AND :date_to

        GROUP BY
            YEAR(t.date),
            MONTH(t.date),
            cur.id,
            cur.code

        ORDER BY month, cur.code
    """)

    rows = db.execute(
        query,
        period_params(date_from, date_to, user.id)
    ).mappings().all()

    return [dict(row) for row in rows]


@router.get("/balances", response_model=list[BalanceReport])
def balances_report(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query = text("""
        SELECT
            a.id AS account_id,
            a.name AS account,
            cur.code AS currency,
            a.initial_balance,

            a.initial_balance + COALESCE(
                SUM(
                    CASE
                        WHEN t.transaction_type_id = 1
                            AND t.account_id = a.id
                        THEN t.amount

                        WHEN t.transaction_type_id = 2
                            AND t.account_id = a.id
                        THEN -t.amount

                        WHEN t.transaction_type_id = 3
                            AND t.account_id = a.id
                        THEN -t.amount

                        WHEN t.transaction_type_id = 3
                            AND t.to_account_id = a.id
                        THEN t.amount

                        ELSE 0
                    END
                ),
                0
            ) AS balance

        FROM accounts a
        JOIN currencies cur ON cur.id = a.currency_id

        LEFT JOIN transactions t
            ON t.user_id = a.user_id
            AND (
                t.account_id = a.id
                OR t.to_account_id = a.id
            )

        WHERE a.user_id = :user_id

        GROUP BY
            a.id,
            a.name,
            cur.id,
            cur.code,
            a.initial_balance

        ORDER BY a.name
    """)

    rows = db.execute(
        query,
        {"user_id": user.id}
    ).mappings().all()

    return [dict(row) for row in rows]
