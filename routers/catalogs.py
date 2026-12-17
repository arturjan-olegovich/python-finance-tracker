from fastapi import APIRouter, Depends, HTTPException
from auth import get_current_user, get_current_admin
from crud import list_named, save_record, delete_record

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
    TypeResponse,
    AccountTypeData,
    CurrencyData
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


def get_catalog_record(db, model, record_id):
    record = db.get(model, record_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Запись не найдена"
        )

    return record


@router.post(
    "/account-types",
    response_model=AccountTypeResponse,
    status_code=201,
    dependencies=[Depends(get_current_admin)]
)
def create_account_type(
    data: AccountTypeData,
    db: Session = Depends(get_db)
):
    record = AccountType(**data.model_dump())

    return save_record(db, record)


@router.put(
    "/account-types/{record_id}",
    response_model=AccountTypeResponse,
    dependencies=[Depends(get_current_admin)]
)
def update_account_type(
    record_id: int,
    data: AccountTypeData,
    db: Session = Depends(get_db)
):
    record = get_catalog_record(db, AccountType, record_id)

    for field, value in data.model_dump().items():
        setattr(record, field, value)

    return save_record(db, record)


@router.delete(
    "/account-types/{record_id}",
    dependencies=[Depends(get_current_admin)]
)
def delete_account_type(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_catalog_record(db, AccountType, record_id)

    return delete_record(db, record)


@router.post(
    "/currencies",
    response_model=CurrencyResponse,
    status_code=201,
    dependencies=[Depends(get_current_admin)]
)
def create_currency(
    data: CurrencyData,
    db: Session = Depends(get_db)
):
    record = Currency(**data.model_dump())

    return save_record(db, record)


@router.put(
    "/currencies/{record_id}",
    response_model=CurrencyResponse,
    dependencies=[Depends(get_current_admin)]
)
def update_currency(
    record_id: int,
    data: CurrencyData,
    db: Session = Depends(get_db)
):
    record = get_catalog_record(db, Currency, record_id)

    for field, value in data.model_dump().items():
        setattr(record, field, value)

    return save_record(db, record)


@router.delete(
    "/currencies/{record_id}",
    dependencies=[Depends(get_current_admin)]
)
def delete_currency(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_catalog_record(db, Currency, record_id)

    return delete_record(db, record)
