from fastapi import FastAPI
from app.routers import users
import uvicorn

app = FastAPI(
    title="Админ-панель",
    description="Как мог сделал",
)

# Подключаем роутеры для пользователей
app.include_router(users.router, prefix="/admin/users", tags=["users"])

if __name__ == "__main__":
    uvicorn.run(app,port=8080)
