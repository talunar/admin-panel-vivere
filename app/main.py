import uvicorn
import logging
from fastapi import FastAPI
from app.config import configure_logging, Settings
from app.routers import users, category


configure_logging()
logger = logging.getLogger(__name__)


app = FastAPI(
    title="Админка приложения vivere"
)

app.include_router(users.router, prefix="/users", tags=["users"])

app.include_router(category.category, prefix="/category", tags=["category"])

# if __name__ == "__main__":
#     settings = Settings()
#     uvicorn.run(app,port=8080)