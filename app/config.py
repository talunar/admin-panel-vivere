from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    secret_key: str = "111" # секретный ключ

    class Config:
        case_sensitive = True

settings = Settings()
