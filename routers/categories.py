from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Category, CategoryType, Transaction, Budget, User
from schemas import CategoryData, CategoryResponse
from crud import get_owned, list_named, save_record, delete_record


router = APIRouter(
    prefix="/api/categories",
    tags=["Категории"]
)


def validate_category(data, db, user_id, category_id=None):
    if db.get(CategoryType, data.category_type_id) is None:
        raise HTTPException(
            status_code=422,
            detail="Тип категории не найден"
        )

    parent_id = data.parent_category_id
    visited = set()

    while parent_id is not None:
        if parent_id == category_id or parent_id in visited:
            raise HTTPException(
                status_code=422,
                detail="Недопустимая иерархия категорий"
            )

        visited.add(parent_id)

        parent = get_owned(db, Category, parent_id, user_id)

        if parent.category_type_id != data.category_type_id:
            raise HTTPException(
                status_code=422,
                detail="Тип родительской категории должен совпадать"
            )

        parent_id = parent.parent_category_id


@router.get("", response_model=list[CategoryResponse])
def get_categories(
    q: str | None = None,
    sort: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return list_named(db, Category, user.id, q, sort)


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return get_owned(db, Category, category_id, user.id)


@router.post("", response_model=CategoryResponse, status_code=201)
def create_category(
    data: CategoryData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    validate_category(data, db, user.id)

    category = Category(
        **data.model_dump(),
        user_id=user.id
    )

    return save_record(db, category)


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    data: CategoryData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    category = get_owned(db, Category, category_id, user.id)

    validate_category(data, db, user.id, category.id)

    if category.category_type_id != data.category_type_id:
        for model, field in (
            (Category, Category.parent_category_id),
            (Transaction, Transaction.category_id),
            (Budget, Budget.category_id)
        ):
            linked_id = db.scalar(
                select(model.id).where(
                    field == category.id
                ).limit(1)
            )

            if linked_id is not None:
                raise HTTPException(
                    status_code=409,
                    detail="Нельзя изменить тип связанной категории"
                )

    for field, value in data.model_dump().items():
        setattr(category, field, value)

    return save_record(db, category)


@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    category = get_owned(db, Category, category_id, user.id)

    return delete_record(db, category)
