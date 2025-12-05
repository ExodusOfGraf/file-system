FROM python:3.11-slim

WORKDIR /app

# Копирование requirements и установка Python зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir --index-url https://pypi.org/simple -r requirements.txt

# Копирование кода приложения
COPY . .

# Создание директории для sandbox
RUN mkdir -p /app/sandbox_data

# Установка переменных окружения по умолчанию
ENV SANDBOX_PATH=/app/sandbox_data

CMD ["python", "main.py"]
