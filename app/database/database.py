import logging
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.config import settings

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# 1. Формирование строки подключения PostgreSQL
# ----------------------------------------------------------------------
# Строка подключения берется из нашего объекта settings, который
# автоматически формирует ее из переменных окружения (host, user, pass, etc.)
SQLALCHEMY_DATABASE_URL = settings.get_settings().DATABASE_URL
# Пример: postgresql+psycopg2://admin:123456@db:5432/store_db

try:
    # Для PostgreSQL connect_args={"check_same_thread": False} НЕ НУЖЕН
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        pool_pre_ping=True # Рекомендовано для стабильных соединений в Docker/сети
    )
    logger.info("Подключение к базе данных PostgreSQL успешно установлено.")
except SQLAlchemyError as e:
    # Если произошла ошибка, логируем и останавливаем приложение
    logger.error(f"Ошибка при подключении к базе данных PostgreSQL: {e}", exc_info=True)
    raise e

# Создаем класс SessionLocal, который будет использоваться для создания сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей SQLAlchemy
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        logger.debug("Сессия базы данных создана.")
        yield db
    except Exception as err:
        # Если в роутере произошла ошибка (исключение):
        db.rollback()
        logger.error(f"Произошла ошибка транзакции. Выполнен rollback. {err}")
        raise
    finally:
        db.close()
        logger.debug("Сессия базы данных закрыта.")