from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from database import get_db
from models import User


password_hasher = PasswordHash.recommended()
DUMMY_HASH = password_hasher.hash("not-a-real-user-password")


def hash_password(password: str):
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str):
    return password_hasher.verify(password, password_hash)


def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Необходимо войти в систему"
        )

    user = db.get(User, user_id)

    if user is None:
        request.session.clear()
        raise HTTPException(
            status_code=401,
            detail="Пользователь не найден"
        )

    return user


def get_current_admin(
    user: User = Depends(get_current_user)
):
    if not user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Недостаточно прав"
        )

    return user
