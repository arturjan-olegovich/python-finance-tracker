from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Account, AccountType, Currency, User, Transaction
from schemas import AccountData, AccountResponse
from crud import get_owned, list_named, save_record, delete_record


router = APIRouter(
    prefix="/api/accounts",
    tags=["Счета"]
)


def validate_account(data, db):
    if db.get(AccountType, data.account_type_id) is None:
        raise HTTPException(
            status_code=422,
            detail="Тип счёта не найден"
        )

    if db.get(Currency, data.currency_id) is None:
        raise HTTPException(
            status_code=422,
            detail="Валюта не найдена"
        )


@router.get("", response_model=list[AccountResponse])
def get_accounts(
    q: str | None = None,
    sort: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return list_named(db, Account, user.id, q, sort)


@router.get("/{account_id}", response_model=AccountResponse)
def get_account(
    account_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return get_owned(db, Account, account_id, user.id)


@router.post("", response_model=AccountResponse, status_code=201)
def create_account(
    data: AccountData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    validate_account(data, db)

    account = Account(
        **data.model_dump(),
        user_id=user.id
    )

    return save_record(db, account)


@router.put("/{account_id}", response_model=AccountResponse)
def update_account(
    account_id: int,
    data: AccountData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    account = get_owned(db, Account, account_id, user.id)

    validate_account(data, db)

    if account.currency_id != data.currency_id:
        transaction_id = db.scalar(
            select(Transaction.id).where(
                or_(
                    Transaction.account_id == account.id,
                    Transaction.to_account_id == account.id
                )
            ).limit(1)
        )

        if transaction_id is not None:
            raise HTTPException(
                status_code=409,
                detail="Нельзя изменить валюту счёта с операциями"
            )

    for field, value in data.model_dump().items():
        setattr(account, field, value)

    return save_record(db, account)


@router.delete("/{account_id}")
def delete_account(
    account_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    account = get_owned(db, Account, account_id, user.id)

    return delete_record(db, account)
