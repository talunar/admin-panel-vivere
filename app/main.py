import uvicorn
import logging
from fastapi import FastAPI
from app.config import configure_logging
from app.routers import users

# Настраиваем логирование один раз при запуске приложения
configure_logging()

# Получаем экземпляр логгера для этого модуля
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Админ-панель",
    description="Админ-панель для просмотра и редактирования данных пользователей",
)

# Подключаем endpoint пользователей
app.include_router(users.router, prefix="/admin/users", tags=["users"])

if __name__ == "__main__":
    uvicorn.run(app,port=8080)