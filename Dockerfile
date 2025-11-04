FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY migrate.sh .
COPY entrypoint.sh .
RUN chmod +x /app/migrate.sh /app/entrypoint.sh

COPY . .

EXPOSE 8080

# Используем entrypoint
ENTRYPOINT ["/app/entrypoint.sh"]