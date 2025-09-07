from sqlalchemy.orm import Session, joinedload
from app.models import models
from app.schemas import schemas
import datetime
import logging

logger = logging.getLogger(__name__)

def get_user(db: Session, user_id: int):
    logger.info(f"Поиск пользователя с ID: {user_id}")
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    logger.info(f"Поиск пользователя по email: {email}")
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    logger.info(f"Получение списка пользователей с пропуска {skip} и лимитом {limit}")
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    logger.info("Начало операции создания пользователя.")
    try:
        db_user = models.User(**user.model_dump(exclude_unset=True))
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        logger.info(f"Пользователь с ID {db_user.id} успешно создан в базе данных.")
        return db_user
    except Exception as e:
        logger.error(f"Ошибка при создании пользователя в базе данных: {e}", exc_info=True)
        db.rollback()
        raise

def update_user(db: Session, db_user: models.User, user_data: schemas.UserUpdate):
    logger.info(f"Начало операции обновления пользователя с ID {db_user.id}.")
    try:
        for field, value in user_data.model_dump(exclude_unset=True).items():
            if field == "birthdate" and value:
                setattr(db_user, field, datetime.datetime.combine(value, datetime.time()))
            else:
                setattr(db_user, field, value)
        db.commit()
        db.refresh(db_user)
        logger.info(f"Пользователь с ID {db_user.id} успешно обновлен в базе данных.")
        return db_user
    except Exception as e:
        logger.error(f"Ошибка при обновлении пользователя с ID {db_user.id}: {e}", exc_info=True)
        db.rollback()
        raise

def delete_user(db: Session, user_id: int):
    logger.info(f"Начало операции удаления пользователя с ID {user_id}.")
    try:
        db_user = db.query(models.User).filter(models.User.id == user_id).first()
        if db_user:
            db.delete(db_user)
            db.commit()
            logger.info(f"Пользователь с ID {user_id} успешно удален из базы данных.")
            return True
        logger.warning(f"Пользователь с ID {user_id} не найден для удаления.")
        return False
    except Exception as e:
        logger.error(f"Ошибка при удалении пользователя с ID {user_id}: {e}", exc_info=True)
        db.rollback()
        raise

