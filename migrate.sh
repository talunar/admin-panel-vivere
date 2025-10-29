#!/bin/bash
set -e # Прекратить выполнение при любой ошибке

# --- 1. Ожидание готовности PostgreSQL ---
echo "Waiting for PostgreSQL service to start on $DATABASE_HOST:$DATABASE_PORT..."

# Используем встроенный Python для проверки доступности сокета БД
python << END
import socket
import time
import os

# Получаем переменные окружения, установленные в docker-compose.yml
host = os.environ.get("DATABASE_HOST", "postgres")
port = 5432 # Порт PostgreSQL в контейнере всегда 5432
timeout = 30 # Максимальное время ожидания

for i in range(timeout):
    try:
        s = socket.create_connection((host, port), 1)
        s.close()
        print("PostgreSQL is up and running!")
        exit(0)
    except socket.error:
        print(f"PostgreSQL not ready, retrying in 1 second... ({i+1}/{timeout})")
        time.sleep(1)

print("Failed to connect to PostgreSQL within the timeout.")
exit(1)
END

# --- 2. Выполнение миграций Alembic ---
echo "Running Alembic migrations (upgrade head)..."
# Alembic использует переменную DATABASE_URL для подключения
alembic upgrade head

# --- 3. Запуск приложения Uvicorn ---
echo "Starting FastAPI application..."

# Проверяем, был ли передан аргумент "--reload"
if [[ "$1" == "--reload" ]]; then
    echo "Running in development mode with --reload."
    # Режим разработки
    exec uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
else
    echo "Running in production mode."
    # Продакшн режим
    exec uvicorn app.main:app --host 0.0.0.0 --port 8080
fi