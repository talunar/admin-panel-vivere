import logging
from sqlalchemy.orm import Session
from app.models import models
from app.schemas import schemas
import datetime
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

logger = logging.getLogger(__name__)


def get_user(db: Session, user_id: int):
    # Получение пользователя по его ID
    logger.info(f"Попытка получить пользователя с ID: {user_id}")
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    # Получение пользователя по его email
    logger.info(f"Попытка получить пользователя по email: {email}")
    return db.query(models.User).filter(models.User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    # Получение списка всех пользователей
    logger.info(f"Получение списка пользователей (skip: {skip}, limit: {limit})")
    return db.query(models.User).offset(skip).limit(limit).all()


def create_user(db: Session, user: schemas.UserCreate):
    # Создание нового пользователя
    logger.info(f"Начало создания пользователя с email: {user.email}.")
    db_user = models.User(
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        birthdate=user.birthdate,
        gender=user.gender,
        mdate=datetime.datetime.now()
    )
    if user.user_params:
        db_user.user_param = models.UserParams(
            **user.user_params.model_dump()
        )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        logger.info(f"Пользователь с ID: {db_user.id} успешно записан в БД.")
        return db_user
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Ошибка БД при создании пользователя {user.email}. Выполнен rollback. Ошибка: {e}", exc_info=True)
        raise e


def update_user(db: Session, user_id: int, user_data: schemas.UserUpdate):
    # Обновление существующего пользователя
    logger.warning(f"Начало обновления пользователя с ID: {user_id}")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        # Обновляем поля пользователя
        update_data = user_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if key == "user_params":
                if db_user.user_param:
                    # Обновляем существующие параметры пользователя
                    user_params_data = update_data['user_params']
                    for param_key, param_value in user_params_data.items():
                        setattr(db_user.user_param, param_key, param_value)
                else:
                    # Создаем новые параметры, если их не было
                    db_user.user_param = models.UserParams(**update_data['user_params'])
            else:
                setattr(db_user, key, value)

        db_user.mdate = datetime.datetime.now()

        try:
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            logger.info(f"Пользователь с ID: {user_id} успешно обновлен в БД.")
            return db_user
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Ошибка БД при обновлении пользователя {user_id}. Выполнен rollback. Ошибка: {e}",
                         exc_info=True)
            raise e

    logger.warning(f"Попытка обновления несуществующего пользователя с ID: {user_id}")
    return None


def delete_user(db: Session, user_id: int):
    # Деактивация профиля пользователя (soft delete)
    logger.warning(f"Начало деактивации пользователя с ID: {user_id}")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        db_user.is_activate = False
        db_user.mdate = datetime.datetime.now()

        try:
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            logger.info(f"Пользователь с ID: {user_id} успешно деактивирован в БД.")
            return True
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Ошибка БД при деактивации пользователя {user_id}. Выполнен rollback. Ошибка: {e}",exc_info=True)
            raise e

    logger.warning(f"Попытка удаления несуществующего пользователя с ID: {user_id}")
    return False