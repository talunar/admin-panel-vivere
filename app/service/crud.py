import logging
from sqlalchemy.orm import Session
from app.models import models
from app.schemas import schemas
import datetime

# Создаем логгер для этого модуля
logger = logging.getLogger(__name__)


def get_user(db: Session, user_id: int):
    """Получение пользователя по его ID."""
    logger.info(f"Попытка получить пользователя с ID: {user_id}")
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    """Получение пользователя по его email."""
    logger.info(f"Попытка получить пользователя по email: {email}")
    return db.query(models.User).filter(models.User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    """Получение списка всех пользователей."""
    logger.info(f"Получение списка пользователей (skip: {skip}, limit: {limit})")
    return db.query(models.User).offset(skip).limit(limit).all()


def create_user(db: Session, user: schemas.UserCreate):
    """Создание нового пользователя с параметрами."""
    logger.info(f"Начало создания нового пользователя с email: {user.email}")
    try:
        user_data = user.model_dump(exclude_unset=True)
        user_params_data = user_data.pop("user_params", None)

        db_user = models.User(**user_data)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        if user_params_data:
            db_user_params = models.UserParams(**user_params_data, user_id=db_user.id)
            db.add(db_user_params)
            db.commit()
            db.refresh(db_user_params)
            logger.info(f"Параметры пользователя для ID: {db_user.id} успешно созданы.")

        logger.info(f"Пользователь с ID: {db_user.id} успешно создан.")
        return db_user
    except Exception as e:
        logger.error(f"Ошибка в CRUD-операции при создании пользователя: {e}", exc_info=True)
        raise e


def update_user(db: Session, db_user: models.User, user_data: schemas.UserUpdate):
    """Обновление существующего пользователя."""
    logger.info(f"Начало обновления пользователя с ID: {db_user.id}")
    try:
        for field, value in user_data.model_dump(exclude_unset=True).items():
            if field == "birthdate" and value:
                setattr(db_user, field, datetime.datetime.combine(value, datetime.time()))
            else:
                setattr(db_user, field, value)
        db_user.mdate = datetime.datetime.now()
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        logger.info(f"Пользователь с ID: {db_user.id} успешно обновлен.")
        return db_user
    except Exception as e:
        logger.error(f"Ошибка в CRUD-операции при обновлении пользователя с ID: {db_user.id}: {e}", exc_info=True)
        raise e


def delete_user(db: Session, user_id: int):
    """Удаление пользователя."""
    logger.warning(f"Начало удаления пользователя с ID: {user_id}")
    try:
        db_user = db.query(models.User).filter(models.User.id == user_id).first()
        if db_user:
            db.delete(db_user)
            db.commit()
            logger.warning(f"Пользователь с ID: {user_id} успешно удален.")
            return True
        logger.warning(f"Попытка удаления несуществующего пользователя с ID: {user_id}")
        return False
    except Exception as e:
        logger.error(f"Ошибка в CRUD-операции при удалении пользователя с ID: {user_id}: {e}", exc_info=True)
        raise e