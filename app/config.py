import logging
from pydantic_settings import BaseSettings

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
)

class Settings(BaseSettings):
    secret_key: str = "111" # секретный ключ

    class Config:
        case_sensitive = True

settings = Settings()
