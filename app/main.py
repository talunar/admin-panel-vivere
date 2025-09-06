import uvicorn
import logging
from fastapi import FastAPI
from app.routers import users

# Логгер для вывода в терминале
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)

app = FastAPI(
    title="Админ-панель",
    description="Админ-панель для просмотра и редактирования данных пользователей",
)

# Подключаем endpoint пользователей
app.include_router(users.router, prefix="/admin/users", tags=["users"])

if __name__ == "__main__":
    uvicorn.run(app,port=8080)