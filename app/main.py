import uvicorn
import logging
from fastapi import FastAPI
from app.config import configure_logging
from app.routers import users


configure_logging()
logger = logging.getLogger(__name__)


app = FastAPI(
    title="Админка приложения vivere"
)

# Подключаем endpoint пользователей
app.include_router(users.router)

if __name__ == "__main__":
    uvicorn.run(app,port=8080)