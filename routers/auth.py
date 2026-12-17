from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import User
from schemas import UserRegister, UserLogin, UserResponse

from auth import (
    hash_password,
    verify_password,
    get_current_user,
    DUMMY_HASH
)


router = APIRouter(
    prefix="/api/auth",
    tags=["Авторизация"]
)


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.scalar(
        select(User).where(User.login == data.login)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Логин уже занят"
        )

    user = User(
        login=data.login,
        password_hash=hash_password(data.password),
        last_name=data.last_name,
        first_name=data.first_name,
        middle_name=data.middle_name,
        is_admin=False
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Не удалось зарегистрировать пользователя"
        )

    db.refresh(user)

    return user


@router.post("/login", response_model=UserResponse)
def login(
    data: UserLogin,
    request: Request,
    db: Session = Depends(get_db)
):
    user = db.scalar(
        select(User).where(User.login == data.login)
    )

    password_hash = user.password_hash if user else DUMMY_HASH
    valid = verify_password(data.password, password_hash)

    if not user or not valid:
        raise HTTPException(
            status_code=401,
            detail="Неверный логин или пароль"
        )

    request.session.clear()
    request.session["user_id"] = user.id

    return user


@router.post("/logout")
def logout(request: Request):
    request.session.clear()

    return {"message": "Вы вышли из системы"}


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return user
