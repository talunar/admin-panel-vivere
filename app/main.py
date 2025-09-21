import uvicorn
from fastapi import FastAPI

from app.routers import users
from app.routers import category

app = FastAPI(
    title="Админ-панель",
    description="Как мог сделал",
)


# # Подключаем роутеры для пользователей
# app.include_router(users.router, prefix="/admin/users", tags=["users"])
app.include_router(category.category, prefix="/category", tags=["category"])


if __name__ == "__main__":
    uvicorn.run(app,port=8080)
