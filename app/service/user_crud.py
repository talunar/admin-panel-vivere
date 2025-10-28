import logging
from sqlalchemy.orm import Session
from app.models import models
# ИЗМЕНЕНО: Импорт из нового файла user_schemas
from app.schemas import user_schemas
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


# ИЗМЕНЕНО: Используем user_schemas.UserCreate
def create_user(db: Session, user: user_schemas.UserCreate):  # Создание нового пользователя
    logger.info(f"Начало создания пользователя с email: {user.email}.")
    db_user = models.User(
        first_name=user.first_name,
        last_name=user.last_name,
        birthdate=user.birthdate,
        email=user.email,
        gender=user.gender,
    )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        logger.info(f"Пользователь с ID: {db_user.id} успешно создан.")

        # Добавляем user_params, если они есть
        if user.user_params:
            user_params_obj = models.UserParams(
                weight=user.user_params.weight,
                height=user.user_params.height,
                user_id=db_user.id
            )
            db.add(user_params_obj)
            db.commit()
            db.refresh(db_user)  # Обновляем, чтобы получить связанные параметры
            logger.info(f"Параметры пользователя для ID: {db_user.id} успешно добавлены.")

        return db_user
    except SQLAlchemyError as e:
        db.rollback()
        # Специальная обработка для IntegrityError
        if isinstance(e, IntegrityError):
            logger.error(f"Ошибка целостности данных при создании пользователя: {e}", exc_info=True)
            # В этом месте можно перебросить HTTPException или более специфичное исключение
        else:
            logger.error(f"Ошибка БД при создании пользователя. Выполнен rollback. Ошибка: {e}", exc_info=True)
        raise e


# ИЗМЕНЕНО: Используем user_schemas.UserUpdate
def update_user(db: Session, user_id: int, user_data: user_schemas.UserUpdate):
    # Обновление существующего пользователя
    logger.info(f"Начало обновления пользователя с ID: {user_id}")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()

    if db_user:
        update_data = user_data.model_dump(exclude_unset=True)

        if 'user_params' in update_data and update_data['user_params']:
            # Обработка вложенной модели user_params
            user_params_data = update_data.pop('user_params')
            db_user_params = db_user.user_param
            if db_user_params:
                # Обновляем существующие параметры
                for key, value in user_params_data.items():
                    setattr(db_user_params, key, value)
            else:
                # Создаем новые параметры, если их не было
                new_params = models.UserParams(user_id=db_user.id, **user_params_data)
                db.add(new_params)

        # Обновляем поля пользователя
        for key, value in update_data.items():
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
            logger.error(f"Ошибка БД при деактивации пользователя {user_id}. Выполнен rollback. Ошибка: {e}",
                         exc_info=True)
            raise e
    logger.warning(f"Попытка деактивации несуществующего пользователя с ID: {user_id}")
    return False
