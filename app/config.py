import logging
import sys
from pydantic_settings import BaseSettings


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
    secret_key: str = "111" # секретный ключ
    class Config:
        case_sensitive = True


settings = Settings()


