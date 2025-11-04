import uvicorn
import logging
from fastapi import FastAPI
from app.config.settings import configure_logging

from app.routers import users, category


configure_logging()
logger = logging.getLogger(__name__)


app = FastAPI(
    title="Админка приложения vivere"
)



app.include_router(users.router, tags=["users"])

app.include_router(category.category, tags=["category"], prefix="/category")


# if __name__ == "__main__":
#     settings = Settings()
#     uvicorn.run(app,port=8080)