FROM python:3.11-slim

WORKDIR /app
# (Optional) system packages for real OCR (Tesseract)
# RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr libtesseract-dev && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ocr_service.py /app/ocr_service.py
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app

EXPOSE 8001
CMD ["uvicorn", "ocr_service:app", "--host", "0.0.0.0", "--port", "8001"]
