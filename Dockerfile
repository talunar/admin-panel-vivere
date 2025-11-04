FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Создаём migrate.sh прямо в Dockerfile
RUN cat > /app/migrate.sh << 'EOF'
#!/bin/bash
set -e

echo "Waiting for PostgreSQL service to start on $DATABASE_HOST:5432..."

python << END
import socket
import time
import os

host = os.environ.get("DATABASE_HOST", "postgres")
port = 5432
timeout = 30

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

echo "Running Alembic migrations (upgrade head)..."
alembic upgrade head
EOF

# Создаём entrypoint.sh прямо в Dockerfile
RUN cat > /app/entrypoint.sh << 'EOF'
#!/bin/bash
set -e

/app/migrate.sh

exec uvicorn app.main:app --host 0.0.0.0 --port 8080
EOF

# Делаем исполняемыми
RUN chmod +x /app/migrate.sh /app/entrypoint.sh

COPY . .

EXPOSE 8080

ENTRYPOINT ["/app/entrypoint.sh"]

#FROM python:3.13-alpine
#
#WORKDIR /app
#
#COPY requirements.txt .
#RUN pip install --no-cache-dir -r requirements.txt
#
#COPY . .
#
#
#RUN sed -i 's/\r$//' /app/migrate.sh /app/entrypoint.sh && \
#    chmod +x /app/migrate.sh /app/entrypoint.sh
#
#
#EXPOSE 8081
#
## Используем entrypoint
#ENTRYPOINT ["/app/entrypoint.sh"]

