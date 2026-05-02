FROM python:3.11-slim

WORKDIR /app

COPY ingestion-worker/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ingestion-worker/worker.py .

CMD ["python", "worker.py"]