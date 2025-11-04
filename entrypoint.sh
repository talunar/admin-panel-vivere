#!/bin/bash
set -e

# Запускаем миграции только если не в dev режиме
if [ "$ENVIRONMENT" != "development" ]; then
    echo "Running migrations..."
    /app/migrate.sh
else
    echo "Development mode: skipping automatic migrations"
fi

# Запускаем приложение
if [ "$ENVIRONMENT" = "development" ]; then
    exec uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
else
    exec uvicorn app.main:app --host 0.0.0.0 --port 8080
fi