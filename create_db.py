import sys
import os
import logging
from app.database.database import engine, Base
from app.models import models  # Важно импортировать модели, чтобы Base "знал" о них

# Настраиваем логирование, чтобы видеть процесс
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Проверяем, что Base не пуст и все модели импортированы
if not Base.metadata.tables:
    logger.error("Нет моделей для создания. Проверьте, импортированы ли модели в create_db.py.")
    sys.exit(1)

# Создаем все таблицы в базе данных, используя метаданные Base
try:
    logger.info("Попытка удаления и пересоздания всех таблиц...")
    # Base.metadata.drop_all(bind=engine) # Это можно использовать для чистого сброса
    Base.metadata.create_all(bind=engine)
    logger.info("Таблицы успешно созданы или обновлены (если БД пустая).")
except Exception as e:
    logger.error(f"Произошла ошибка при создании таблиц: {e}")
    sys.exit(1)
