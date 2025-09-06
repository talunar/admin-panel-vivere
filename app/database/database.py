import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Получение абсолютного пути к директории, где находится этот файл.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# Создаем объект engine для подключения к базе данных SQLite
# "sqlite:///./sql_app.db" означает, что файл базы данных будет создан
# в корневой директории проекта с именем sql_app.db
SQLALCHEMY_DATABASE_URL = "sqlite:///./sql_app.db"

# Используем os.path.join, чтобы создать надежный путь к файлу БД.
# "..", ".." поднимается на два уровня вверх, чтобы оказаться в корне проекта.
db_path = os.path.join(BASE_DIR, "..", "..", "sql_app.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{db_path}"

# Создание экземпляра движка SQLAlchemy
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Создаем класс SessionLocal, который будет использоваться для создания сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей SQLAlchemy
Base = declarative_base()

# Зависимость (Dependency) для получения сессии базы данных
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
