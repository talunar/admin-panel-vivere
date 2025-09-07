from typing import List
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.schemas import schemas
from app.service import crud
from app.database.database import get_db
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Роут для создания нового пользователя
@router.post("/", response_model=schemas.UserBase, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Создание нового пользователя.
    """
    logger.info("Попытка создать нового пользователя.")

    db_user = crud.get_user_by_email(db, email=str(user.email))
    if db_user:
        logger.warning(f"Попытка регистрации с существующим email: {user.email}")
        raise HTTPException(status_code=400, detail="Email already registered")

    try:
        # Логируем только нечувствительные данные, такие как email
        logger.info(f"Создание пользователя с email: {user.email}")

        created_user = crud.create_user(db=db, user=user)

        logger.info(f"Пользователь успешно создан с ID: {created_user.id}")

        return created_user
    except Exception as e:
        logger.error(f"Произошла ошибка при создании пользователя: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Произошла внутренняя ошибка сервера.")


# Роут для получения списка всех пользователей
@router.get("/", response_model=List[schemas.UserBase])
def read_users(db: Session = Depends(get_db)):
    """
    Получение списка всех пользователей.
    """
    try:
        logger.info("Попытка получить список всех пользователей.")
        users = crud.get_users(db=db)
        logger.info(f"Получен список из {len(users)} пользователей.")
        return users
    except Exception as e:
        logger.error(f"Произошла ошибка при получении списка пользователей: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Произошла внутренняя ошибка сервера.")


# Роут для получения пользователя по его ID
@router.get("/{user_id}", response_model=schemas.UserBase)
def read_user(user_id: int, db: Session = Depends(get_db)):
    """
    Получение пользователя по его ID.
    """
    try:
        logger.info(f"Попытка получить пользователя с ID: {user_id}")
        db_user = crud.get_user(db=db, user_id=user_id)
        if db_user is None:
            logger.warning(f"Пользователь с ID: {user_id} не найден.")
            raise HTTPException(status_code=404, detail="User not found")
        logger.info(f"Пользователь с ID: {user_id} успешно получен.")
        return db_user
    except Exception as e:
        logger.error(f"Произошла ошибка при получении пользователя с ID: {user_id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Произошла внутренняя ошибка сервера.")


# Роут для обновления существующего пользователя
@router.put("/{user_id}", response_model=schemas.UserBase)
def update_user(user_id: int, user_data: schemas.UserUpdate, db: Session = Depends(get_db)):
    """
    Обновление существующего пользователя по ID.
    """
    try:
        logger.info(f"Попытка обновить пользователя с ID: {user_id}")

        db_user = crud.get_user(db, user_id=user_id)
        if not db_user:
            logger.warning(f"Попытка обновления несуществующего пользователя с ID: {user_id}")
            raise HTTPException(status_code=404, detail="User not found")

        updated_user = crud.update_user(db=db, db_user=db_user, user_data=user_data)
        logger.info(f"Пользователь с ID: {user_id} успешно обновлен.")

        return updated_user
    except Exception as e:
        logger.error(f"Произошла ошибка при обновлении пользователя с ID: {user_id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Произошла внутренняя ошибка сервера.")


#Роут для удаления пользователя
@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    Удаление пользователя по ID.
    """
    try:
        logger.info(f"Попытка удалить пользователя с ID: {user_id}")
        db_user = crud.get_user(db=db, user_id=user_id)
        if not db_user:
            logger.warning(f"Попытка удаления несуществующего пользователя с ID: {user_id}")
            raise HTTPException(status_code=404, detail="User not found")
        crud.delete_user(db=db, user_id=user_id)
        logger.info(f"Пользователь с ID: {user_id} успешно удален.")
        return {"message": "User deleted successfully"}
    except Exception as e:
        logger.error(f"Произошла ошибка при удалении пользователя с ID: {user_id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Произошла внутренняя ошибка сервера.")


