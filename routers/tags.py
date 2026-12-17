from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Tag, User
from schemas import TagData, TagResponse
from crud import get_owned, list_named, save_record, delete_record


router = APIRouter(
    prefix="/api/tags",
    tags=["Теги"]
)


@router.get("", response_model=list[TagResponse])
def get_tags(
    q: str | None = None,
    sort: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return list_named(db, Tag, user.id, q, sort)


@router.get("/{tag_id}", response_model=TagResponse)
def get_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return get_owned(db, Tag, tag_id, user.id)


@router.post("", response_model=TagResponse, status_code=201)
def create_tag(
    data: TagData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    tag = Tag(
        name=data.name,
        user_id=user.id
    )

    return save_record(db, tag)


@router.put("/{tag_id}", response_model=TagResponse)
def update_tag(
    tag_id: int,
    data: TagData,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    tag = get_owned(db, Tag, tag_id, user.id)

    tag.name = data.name

    return save_record(db, tag)


@router.delete("/{tag_id}")
def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    tag = get_owned(db, Tag, tag_id, user.id)

    return delete_record(db, tag)
