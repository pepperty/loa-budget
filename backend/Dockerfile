# backend/Dockerfile
FROM python:3.11-slim AS base

# Prevent .pyc files, force stdout flush
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System packages (compiler, etc. if you need Postgres or OCR add-ons later)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
  && rm -rf /var/lib/apt/lists/*

# Install dependencies first (cache-friendly)
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy the app code
COPY . .

EXPOSE 8000

# Start FastAPI (dev mode: --reload, prod: add --workers 2+)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
