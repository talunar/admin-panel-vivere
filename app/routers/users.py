import logging
from fastapi import APIRouter, HTTPException, Depends, status, Response
from sqlalchemy.orm import Session
from typing import List
from app.schemas import schemas
from app.service import crud
from app.database.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/users",
    tags=["users"]
)


@router.post("/", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Создание нового пользователя
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400,detail="Email уже зарегистрирован.")
    return crud.create_user(db=db, user=user)


@router.get("/", response_model=List[schemas.User])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # Получение списка всех пользователей
    users = crud.get_users(db, skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=schemas.User)
def read_user(user_id: int, db: Session = Depends(get_db)):
    db_user = crud.get_user(db, user_id=user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден.")
    return db_user

@router.put("/{user_id}", response_model=schemas.User)
def update_user(user_id: int, user_data: schemas.UserUpdate, db: Session = Depends(get_db)):
    # Обновление пользователя
    db_user = crud.get_user(db, user_id=user_id)
    if not db_user:
        logger.warning(f"Попытка обновления: пользователь с ID: {user_id} не найден (404).")
        raise HTTPException(status_code=404, detail="Пользователь не найден.")

    # Проверка на конфликт email
    if user_data.email is not None and user_data.email != db_user.email:
        existing_user_by_email = crud.get_user_by_email(db, email=user_data.email)
        if existing_user_by_email and existing_user_by_email.id != user_id:
            logger.warning(f"Конфликт email: email {user_data.email} уже занят другим пользователем.")
            raise HTTPException(status_code=400, detail="Email уже зарегистрирован.")

    updated_user = crud.update_user(db=db, user_id=user_id, user_data=user_data)
    if not updated_user:
        logger.error(f"Внутренняя ошибка при обновлении пользователя ID: {user_id}.")
        raise HTTPException(status_code=500, detail="Не удалось обновить данные.")
    logger.info(f"Пользователь с ID: {user_id} успешно обновлен.")
    return updated_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    # Деактивация пользователя
    was_deleted = crud.delete_user(db=db, user_id=user_id)
    if not was_deleted:
        logger.warning(f"Попытка удаления: пользователь с ID: {user_id} не найден (404).")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден.")
    logger.info(f"Пользователь с ID: {user_id} успешно деактивирован.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)

