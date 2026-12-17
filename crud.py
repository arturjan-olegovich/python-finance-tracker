from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError


def get_owned(db, model, record_id, user_id):
    record = db.scalar(
        select(model).where(
            model.id == record_id,
            model.user_id == user_id
        )
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Запись не найдена"
        )

    return record


def list_named(db, model, user_id=None, q=None, sort="asc"):
    query = select(model)

    if user_id is not None:
        query = query.where(model.user_id == user_id)

    if q:
        query = query.where(
            model.name.contains(q, autoescape=True)
        )

    if sort == "desc":
        query = query.order_by(model.name.desc(), model.id)
    else:
        query = query.order_by(model.name.asc(), model.id)

    return db.scalars(query).all()


def save_record(db, record):
    db.add(record)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Нарушение ограничений целостности"
        )

    db.refresh(record)

    return record


def delete_record(db, record):
    db.delete(record)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Невозможно удалить связанную запись"
        )

    return {"message": "Запись удалена"}
