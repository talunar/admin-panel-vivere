import logging
from fastapi import APIRouter, HTTPException, Depends, status, Response
from sqlalchemy.orm import Session
from typing import List
from app.schemas import user_schemas
from app.service import user_crud
from app.database.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/users",
    tags=["users"]
)


@router.post("/", response_model=user_schemas.User, status_code=status.HTTP_201_CREATED, summary="Создать нового пользователя")
def create_user(user: user_schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = user_crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400,detail="Email уже зарегистрирован.")
    return user_crud.create_user(db=db, user=user)



@router.get("/", response_model=List[user_schemas.User], summary="Получить список всех пользователей")
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    users = user_crud.get_users(db, skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=user_schemas.User, summary="Поиск пользователя")
def read_user(user_id: int, db: Session = Depends(get_db)):
    db_user = user_crud.get_user(db, user_id=user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден.")
    return db_user

@router.put("/{user_id}", response_model=user_schemas.User, summary="Обновить данные пользователя")
def update_user(user_id: int, user_data: user_schemas.UserUpdate, db: Session = Depends(get_db)):
    db_user = user_crud.get_user(db, user_id=user_id)
    if not db_user:
        logger.warning(f"Пользователь с ID: {user_id} не найден (404).")
        raise HTTPException(status_code=404, detail="Пользователь не найден.")

    # Проверка на конфликт email
    if user_data.email is not None and user_data.email != db_user.email:
        existing_user_by_email = user_crud.get_user_by_email(db, email=user_data.email)
        if existing_user_by_email and existing_user_by_email.id != user_id:
            logger.warning(f"Конфликт email: {user_data.email} уже занят другим пользователем.")
            raise HTTPException(status_code=400, detail="Email уже зарегистрирован.")

    updated_user = user_crud.update_user(db=db, user_id=user_id, user_data=user_data)
    if not updated_user:
        logger.error(f"Внутренняя ошибка при обновлении пользователя ID: {user_id}.")
        raise HTTPException(status_code=500, detail="Не удалось обновить данные.")
    logger.info(f"Пользователь с ID={user_id} успешно обновлен.")
    return updated_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Деактивировать пользователя")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    was_deleted = user_crud.delete_user(db=db, user_id=user_id)
    if not was_deleted:
        logger.warning(f"Попытка удаления: пользователь с ID={user_id} не найден (404).")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден.")
    logger.info(f"Пользователь с ID: {user_id} успешно деактивирован.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/activate/{user_id}", status_code=status.HTTP_200_OK, summary="Активировать пользователя")
def activate_user_route(user_id: int, db: Session = Depends(get_db)):

    was_activated = user_crud.activate_user(db=db, user_id=user_id)

    if not was_activated:
        raise HTTPException(status_code=404, detail="Пользователь не найден.")

    return {"message": f"Пользователь с ID={user_id} успешно активирован."}