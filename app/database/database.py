import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

logger = logging.getLogger(__name__)

# Получение абсолютного пути к директории, где находится этот файл.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Создаем объект engine для подключения к базе данных SQLite
SQLALCHEMY_DATABASE_URL = "sqlite:///./sql_app.db"

# Используем os.path.join, чтобы создать надежный путь к файлу БД.
# "..", ".." поднимается на два уровня вверх, чтобы оказаться в корне проекта.
db_path = os.path.join(BASE_DIR, "..", "..", "sql_app.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{db_path}"

# Создание экземпляра движка SQLAlchemy
# Используем блок try...except для обработки ошибок подключения
try:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
    )
    # Если подключение успешно, записываем информацию в лог
    logger.info("Подключение к базе данных успешно установлено.")
except SQLAlchemyError as e:
    # Если произошла ошибка ERROR останавливается приложение, что приложения не работало без подключения к БД
    logger.error(f"Ошибка при подключении к базе данных: {e}", exc_info=True)
    raise e

# Создаем класс SessionLocal, который будет использоваться для создания сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей SQLAlchemy
Base = declarative_base()

# Зависимость (Dependency) для получения сессии базы данных
def get_db():
    db = SessionLocal()
    try:
        logger.debug("Сессия базы данных создана.")
        yield db
    except Exception as e:
        # Если в роутере произошла ошибка (исключение):
        db.rollback()
        logger.error("Произошла ошибка транзакции. Выполнен rollback.")
        raise
    finally:
        db.close()
        logger.debug("Сессия базы данных закрыта.")
