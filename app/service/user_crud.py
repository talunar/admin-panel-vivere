import logging
from sqlalchemy.orm import Session
from app.models import models
from app.schemas import user_schemas
import datetime
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

logger = logging.getLogger(__name__)


def is_user_active(db: Session, user_id: int) -> bool:
    user = get_user(db, user_id)

    if not user:
        logger.warning(f"Пользователь с ID: {user_id} не найден.")
        return False
    return user.is_activate


def get_user(db: Session, user_id: int):
    logger.info(f"Пользователя с ID: {user_id}")
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    logger.info(f"Пользователь с email: {email}.")
    return db.query(models.User).filter(models.User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    logger.info(f"Список пользователей получен.")
    return db.query(models.User).offset(skip).limit(limit).all()


def create_user(db: Session, user: user_schemas.UserCreate):  # Создание нового пользователя
    logger.info(f"Создания пользователя с email: {user.email}.")
    try:
        if get_user_by_email(db, email=user.email):
            logger.warning(f"Попытка создать пользователя. Email уже зарегистрирован: {user.email}")
            raise ValueError("Email уже зарегистрирован.")

        db_user = models.User(
            first_name=user.first_name,
            last_name=user.last_name,
            birthdate=user.birthdate,
            email=user.email,
            gender=user.gender,
        )

        db.add(db_user)

        if user.user_params:
            user_params_obj = models.UserParams(
                weight=user.user_params.weight,
                height=user.user_params.height,
                user=db_user
            )

            db.add(user_params_obj)
            logger.info(f"Параметры пользователя добавлены в транзакцию.")


        db.commit()
        db.refresh(db_user)
        logger.info(f"Пользователь с ID: {db_user.id} и его параметры успешно созданы.")

        return db_user

    except IntegrityError as e:
        db.rollback()
        logger.error(f"Ошибка целостности данных при создании пользователя: {e}.", exc_info=True)
        raise ValueError("Ошибка: Email или другое уникальное поле уже занято.")

    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Неизвестная ошибка при создании пользователя: {e}.", exc_info=True)
        raise e


def update_user(db: Session, user_id: int, user_data: user_schemas.UserUpdate):
    logger.info(f"Обновление данных пользователя с ID: {user_id}.")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()

    if db_user:
        update_data = user_data.model_dump(exclude_unset=True)

        if 'user_params' in update_data and update_data['user_params']:

            user_params_data = update_data.pop('user_params')
            db_user_params = db_user.user_param
            if db_user_params:
                for key, value in user_params_data.items():
                    setattr(db_user_params, key, value)
            else:

                new_params = models.UserParams(user_id=db_user.id, **user_params_data)
                db.add(new_params)

        for key, value in update_data.items():
            setattr(db_user, key, value)

        db_user.mdate = datetime.datetime.now()

        try:
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            logger.info(f"Пользователь с ID: {user_id} успешно обновлен.")
            return db_user
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Ошибка при обновлении пользователя {user_id}: {e}.",
                         exc_info=True)
            raise e

    logger.warning(f"Обновления несуществующего пользователя с ID: {user_id}.")
    return None


def delete_user(db: Session, user_id: int):

    logger.warning(f"Деактивации пользователя с ID: {user_id}.")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        db_user.is_activate = False
        db_user.mdate = datetime.datetime.now()

        try:
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            logger.info(f"Пользователь с ID: {user_id} успешно деактивирован.")
            return True
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Ошибка при деактивации пользователя {user_id}: {e}.",
                         exc_info=True)
            raise e
    logger.warning(f"Деактивации несуществующего пользователя с ID: {user_id}.")
    return False


def activate_user(db: Session, user_id: int) -> bool:
    logger.warning(f"Начало активации пользователя с ID: {user_id}")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()

    if db_user:
        if db_user.is_activate:
            logger.info(f"Пользователь с ID: {user_id} уже активен.")
            return True

        db_user.is_activate = True
        db_user.mdate = datetime.datetime.now()

        try:
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            logger.info(f"Пользователь с ID: {user_id} успешно активирован.")
            return True
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Ошибка при активации пользователя {user_id}: {e}.",
                         exc_info=True)
            raise e

    logger.warning(f"Активация несуществующего пользователя с ID: {user_id}.")
    return False