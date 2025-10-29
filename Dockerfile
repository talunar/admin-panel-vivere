# Используем минимальный образ Python 3.11
FROM python:3.13-slim

# Устанавливаем рабочий каталог внутри контейнера
WORKDIR /app

# Копируем и устанавливаем зависимости
# Мы предполагаем, что у вас есть файл requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY migrate.sh .
RUN chmod +x /app/migrate.sh
# Копируем весь код приложения (включая папку app/)
COPY . .

# Открываем порт, который используется Uvicorn (8080)
EXPOSE 8080

# Команда для запуска Uvicorn.
# Мы используем Uvicorn напрямую, указывая, где находится экземпляр приложения: main:app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]