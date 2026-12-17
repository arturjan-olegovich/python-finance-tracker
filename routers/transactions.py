from datetime import date, datetime, time
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, or_
from sqlalchemy.orm import Session, selectinload

from auth import get_current_user
from database import get_db
from models import Transaction, Account, Category, Tag, User
from schemas import TransactionData, TransactionResponse
from crud import get_owned, save_record, delete_record


router = APIRouter(
    prefix="/api/transactions",
    tags=["Транзакции"]
)


def validate_transaction(data, db, user_id):
    account = get_owned(db, Account, data.account_id, user_id)

    if data.transaction_type_id == 3:
        if data.to_account_id is None:
            raise HTTPException(
                status_code=422,
                detail="Укажите счёт получателя"
            )

        if data.account_id == data.to_account_id:
            raise HTTPException(
                status_code=422,
                detail="Нельзя перевести средства на тот же счёт"
            )

        recipient = get_owned(
            db, Account, data.to_account_id, user_id
        )

        if account.currency_id != recipient.currency_id:
            raise HTTPException(
                status_code=422,
                detail="Валюты счетов должны совпадать"
            )

        if data.category_id is not None:
            raise HTTPException(
                status_code=422,
                detail="Для перевода категория не указывается"
            )

    elif data.transaction_type_id in (1, 2):
        if data.category_id is None:
            raise HTTPException(
                status_code=422,
                detail="Укажите категорию"
            )

        if data.to_account_id is not None:
            raise HTTPException(
                status_code=422,
                detail="Счёт получателя используется только для переводов"
            )

        category = get_owned(
            db, Category, data.category_id, user_id
        )

        if category.category_type_id != data.transaction_type_id:
            raise HTTPException(
                status_code=422,
                detail="Категория не соответствует типу транзакции"
            )

    else:
        raise HTTPException(
            status_code=422,
            detail="Неизвестный тип транзакции"
        )

    tags = [
        get_owned(db, Tag, tag_id, user_id)
        for tag_id in dict.fromkeys(data.tag_ids)
    ]

    return tags


@router.get("", response_model=list[TransactionResponse])
def get_transactions(
    date_from: date | None = None,
    date_to: date | None = None,
    transaction_type_id: int | None = None,
    account_id: int | None = None,
    category_id: int | None = None,
    tag_id: int | None = None,
    q: str | None = None,
    sort: Literal["asc", "desc"] = "desc",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query = select(Transaction).where(
        Transaction.user_id == user.id
    ).options(
        selectinload(Transaction.account),
        selectinload(Transaction.to_account),
        selectinload(Transaction.category),
        selectinload(Transaction.transaction_type),
        selectinload(Transaction.tags)
    )

    if date_from and date_to and date_from > date_to:
        raise HTTPException(
            status_code=422,
            detail="Некорректный диапазон дат"
        )

    if date_from:
        query = query.where(
            Transaction.date >= datetime.combine(
                date_from, time.min
            )
        )

    if date_to:
        query = query.where(
            Transaction.date <= datetime.combine(
                date_to, time.max
            )
        )

    if transaction_type_id is not None:
        query = query.where(
            Transaction.transaction_type_id == transaction_type_id
        )

    if account_id is not None:
        query = query.where(
            or_(
                Transaction.account_id == account_id,
                Transaction.to_account_id == account_id
            )
        )

    if category_id is not None:
        query = query.where(
            Transaction.category_id == category_id
        )

    if tag_id is not None:
        query = query.where(
            Transaction.tags.any(Tag.id == tag_id)
        )

    if q:
        query = query.where(
            Transaction.comment.contains(q, autoescape=True)
        )

    if sort == "asc":
        query = query.order_by(
            Transaction.date.asc(),
            Transaction.id.asc()
        )
    else:
        query = query.order_by(
            Transaction.date.desc(),
            Transaction.id.desc()
        )

    return db.scalars(query).all()


@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return get_owned(db, Transaction, transaction_id, user.id)


@router.post("", response_model=TransactionResponse, status_code=201)
def create_transaction(
    data: TransactionData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    tags = validate_transaction(data, db, user.id)

    transaction = Transaction(
        **data.model_dump(exclude={"tag_ids"}),
        user_id=user.id
    )

    transaction.tags = tags

    return save_record(db, transaction)


@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(
    transaction_id: int,
    data: TransactionData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    transaction = get_owned(
        db, Transaction, transaction_id, user.id
    )

    tags = validate_transaction(data, db, user.id)

    for field, value in data.model_dump(
        exclude={"tag_ids"}
    ).items():
        setattr(transaction, field, value)

    transaction.tags = tags

    return save_record(db, transaction)


@router.delete("/{transaction_id}")
def delete_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    transaction = get_owned(
        db, Transaction, transaction_id, user.id
    )

    return delete_record(db, transaction)
