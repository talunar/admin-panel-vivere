import logging
import sys
from pathlib import Path
from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


# Настраиваем базовые пути и логирование
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / '.env'

def configure_logging():
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    if not root_logger.handlers:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
    root_logger.info("Логирование успешно настроено.")


# Класс, который будет загружать переменные из окружения
class Settings(BaseSettings):
    # Pydantic автоматически ищет эти переменные в окружении
    # DATABASE_URL: postgresql://vivere_user:vivere_password@db/vivere_db
    #DATABASE_URL: str

    # Основные настройки
    SECRET_KEY: str = "default_secret_key"
    HOST: str = "0.0.0.0"
    PORT: int = 8080

    # Настройки PostgreSQL (берутся из docker-compose.yml или .env)
    DATABASE_HOST: str = "localhost" # 'db' в контексте Docker Compose
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "store_db"
    DATABASE_USER: str = "admin"
    DATABASE_PASSWORD: str = "123456"

    # Конфигурация Pydantic для чтения .env файла
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        """Формирует строку подключения PostgreSQL."""
        # Используем psycopg2 (по умолчанию) для SQLAlchemy с PostgreSQL
        return (
            f"postgresql+psycopg2://{self.DATABASE_USER}:{self.DATABASE_PASSWORD}@"
            f"{self.DATABASE_HOST}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"
        )


# Создаем единственный экземпляр настроек
settings = Settings()

def get_settings():
    """Возвращает экземпляр настроек."""
    return settings
