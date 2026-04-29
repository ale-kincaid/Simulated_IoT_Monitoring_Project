FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY simulated_sensors.py .

CMD ["python", "simulated_sensors.py"]