FROM python:3.11-slim

WORKDIR /app

COPY sim_sensors/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY sim_sensors/simulated_sensors.py .

CMD ["python", "simulated_sensors.py"]