import logging
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.schemas import schemas
from app.service import crud
from app.database.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter()

# Роут для создания нового пользователя
@router.post("/", response_model=schemas.UserBase, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    logger.info("Попытка создать нового пользователя.")
    db_user = crud.get_user_by_email(db, email=str(user.email))
    if db_user:
        logger.warning(f"Попытка регистрации с существующим email: {user.email}")
        raise HTTPException(status_code=400, detail="Email already registered")

    try:
        created_user = crud.create_user(db=db, user=user)
        logger.info(f"Пользователь успешно создан с ID: {created_user.id}")
        return created_user
    except Exception as e:
        logger.error(f"Произошла ошибка при создании пользователя: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Произошла внутренняя ошибка сервера.")

# Роут для получения списка всех пользователей
@router.get("/", response_model=List[schemas.User])
def read_users(db: Session = Depends(get_db)):
    return crud.get_users(db=db)

# Роут для получения пользователя по его ID
@router.get("/{user_id}", response_model=schemas.User)
def read_user(user_id: int, db: Session = Depends(get_db)):
    db_user = crud.get_user(db=db, user_id=user_id)
    if not db_user:
        logger.warning(f"Попытка получить данные для несуществующего пользователя с ID: {user_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return db_user

# Роут для обновления данных пользователя
@router.put("/{user_id}", response_model=schemas.User)
def update_user(user_id: int, user_data: schemas.UserUpdate, db: Session = Depends(get_db)):
    logger.info(f"Попытка обновить пользователя с ID: {user_id}")
    db_user = crud.get_user(db, user_id=user_id)
    if not db_user:
        logger.warning(f"Попытка обновления несуществующего пользователя с ID: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")

    if user_data.email and user_data.email != db_user.email:
        existing_user = crud.get_user_by_email(db, email=user_data.email)
        if existing_user and existing_user.id != user_id:
            logger.warning(
                f"Конфликт email при обновлении пользователя {user_id}: email {user_data.email} уже занят пользователем {existing_user.id}")
            raise HTTPException(status_code=400, detail="Email already registered")

    updated_user = crud.update_user(db=db, db_user=db_user, user_data=user_data)
    logger.info(f"Пользователь с ID: {user_id} успешно обновлен.")

    return updated_user

# Роут для удаления пользователя
@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    logger.info(f"Получен запрос на деактивацию пользователя с ID: {user_id}")

    # Сначала проверяем существование пользователя
    db_user = crud.get_user(db=db, user_id=user_id)
    if not db_user:
        logger.warning(f"Попытка удаления несуществующего пользователя с ID: {user_id}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    # Если пользователь найден, удаляем его
    try:
        crud.delete_user(db=db, user_id=user_id)
        logger.info(f"Пользователь с ID: {user_id} успешно деактивирован.")
    except Exception as e:
        logger.error(f"Произошла ошибка при удалении пользователя с ID: {user_id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Произошла внутренняя ошибка сервера.")


