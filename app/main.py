import os
import uvicorn
import logging
from fastapi import FastAPI
from app.routers import users

# Создаем директорию для логов, если она не существует
if not os.path.exists("logs"):
    os.makedirs("logs")

# Логгер применяться ко всему приложению
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        # Обработчик для вывода в консоль
        logging.StreamHandler(),
        # Обработчик для записи в файл
        logging.FileHandler("logs/app.log", encoding="utf-8")
    ]
)

# Настройка FastAPI
app = FastAPI(
    title="Админ-панель",
    description="Админ-панель для просмотра и редактирования данных пользователей",
)

# Подключаем хендлеры пользователей
app.include_router(users.router, prefix="/admin/users", tags=["users"])

if __name__ == "__main__":
    uvicorn.run(app,port=8080)
