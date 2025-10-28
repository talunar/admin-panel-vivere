import logging
import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from typing import List, Optional

# Важно: models должен быть импортирован, если вы его не импортировали ранее
from app.models import models
from app.schemas import category_schemas

logger = logging.getLogger(__name__)


def get_category(db: Session, category_id: int) -> Optional[models.Category]:
    return db.query(models.Category).filter(models.Category.id == category_id).first()


def get_active_categories(db: Session, skip: int = 0, limit: int = 100) -> List[models.Category]:
    # Получение списка ТОЛЬКО активных категорий
    logger.info(f"Получение списка активных категорий (skip: {skip}, limit: {limit})")
    return db.query(models.Category).filter(models.Category.ddate.is_(None)).offset(skip).limit(limit).all()


def create_category(db: Session, category_data: category_schemas.CategoryCreate, user_id: int) -> Optional[
    models.Category]:
    logger.info(f"Начало создания категории: {category_data.title} пользователем ID: {user_id}")
    try:

        db_category = models.Category(
            **category_data.model_dump(),
            cuser=user_id
        )

        db.add(db_category)
        db.commit()
        db.refresh(db_category)
        logger.info(f"Категория ID: {db_category.id} успешно создана.")
        return db_category
    except IntegrityError as e:
        db.rollback()

        if "UNIQUE constraint failed" in str(e) or "Duplicate entry" in str(e):
            logger.warning(f"Попытка создать категорию с неуникальным названием: {category_data.title}")
            return None
        logger.error(f"Ошибка БД при создании категории: {e}", exc_info=True)
        raise e
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Ошибка БД при создании категории: {e}", exc_info=True)
        raise e


def update_category(db: Session, category_id: int, category_data: category_schemas.CategoryUpdate, user_id: int) -> \
Optional[models.Category]:
    logger.info(f"Начало обновления категории с ID: {category_id} пользователем ID: {user_id}")

    db_category = db.query(models.Category).filter(
        models.Category.id == category_id,
        models.Category.ddate.is_(None)
    ).first()

    if db_category:
        update_data = category_data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(db_category, key, value)

        db_category.mdate = datetime.datetime.now()
        db_category.muser = user_id  # Записываем ID обновившего

        try:
            db.add(db_category)
            db.commit()
            db.refresh(db_category)
            logger.info(f"Категория ID: {category_id} успешно обновлена.")
            return db_category
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Ошибка БД при обновлении категории {category_id}. Ошибка: {e}", exc_info=True)
            raise e

    logger.warning(f"Попытка обновления несуществующей/отключенной категории с ID: {category_id}")
    return None


def delete_category(db: Session, category_id: int, user_id: int) -> bool:
    logger.warning(f"Начало деактивации категории с ID: {category_id} пользователем ID: {user_id}")
    db_category = db.query(models.Category).filter(
        models.Category.id == category_id,
        models.Category.ddate.is_(None)
    ).first()

    if db_category:
        db_category.ddate = datetime.datetime.now()
        db_category.duser = user_id  # Записываем ID удалившего

        try:
            db.add(db_category)
            db.commit()
            logger.info(f"Категория ID: {category_id} успешно деактивирована.")
            return True
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Ошибка БД при деактивации категории {category_id}. Ошибка: {e}", exc_info=True)
            raise e

    logger.warning(f"Попытка деактивации несуществующей/отключенной категории с ID: {category_id}")
    return False


def activate_category(db: Session, category_id: int, user_id: int) -> Optional[models.Category]:
    logger.info(f"Начало реактивации категории с ID: {category_id} пользователем ID: {user_id}")

    db_category = db.query(models.Category).filter(
        models.Category.id == category_id
    ).first()

    if db_category and db_category.ddate is not None:
        db_category.ddate = None
        db_category.duser = None

        db_category.mdate = datetime.datetime.now()
        db_category.muser = user_id

        try:
            db.add(db_category)
            db.commit()
            db.refresh(db_category)
            logger.info(f"Категория ID: {category_id} успешно реактивирована.")
            return db_category
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Ошибка БД при реактивации категории {category_id}. Ошибка: {e}", exc_info=True)
            raise e

    logger.warning(f"Попытка реактивации несуществующей или уже активной категории с ID: {category_id}")
    return None