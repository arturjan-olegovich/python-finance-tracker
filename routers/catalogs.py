from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from crud import list_named

from models import (
    AccountType,
    Currency,
    CategoryType,
    TransactionType
)

from schemas import (
    AccountTypeResponse,
    CurrencyResponse,
    TypeResponse
)


router = APIRouter(
    prefix="/api",
    tags=["Справочники"],
    dependencies=[Depends(get_current_user)]
)


@router.get("/account-types", response_model=list[AccountTypeResponse])
def get_account_types(
    q: str | None = None,
    sort: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db)
):
    return list_named(db, AccountType, q=q, sort=sort)


@router.get("/currencies", response_model=list[CurrencyResponse])
def get_currencies(
    q: str | None = None,
    sort: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db)
):
    return list_named(db, Currency, q=q, sort=sort)


@router.get("/category-types", response_model=list[TypeResponse])
def get_category_types(db: Session = Depends(get_db)):
    return list_named(db, CategoryType)


@router.get("/transaction-types", response_model=list[TypeResponse])
def get_transaction_types(db: Session = Depends(get_db)):
    return list_named(db, TransactionType)
