# Используем официальный образ Python
FROM python:3.11-slim

# Устанавливаем зависимости ОС (для psycopg2 и т.д.)
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем зависимости
COPY requirements.txt .

# Устанавливаем Python-пакеты
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код
COPY . .

# Открываем порт (Flask по умолчанию на 5000)
EXPOSE 5000

# Запускаем приложение
CMD ["python", "flask_server.py"]