import logging
import sys
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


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


class Settings(BaseSettings):
    secret_key: str = Field( validation_alias="SECRET_KEY")

    database_host: str = Field(validation_alias="DATABASE_HOST")
    database_name: str = Field(validation_alias="DATABASE_NAME")
    database_user: str = Field(validation_alias="DATABASE_USER")
    database_password: str = Field(validation_alias="DATABASE_PASSWORD")

    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        extra='ignore',
        env_file_encoding='utf-8'
    )


def settings():
    return None