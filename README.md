# IoT Environmental Monitoring Platform

A lightweight distributed systems project that simulates environmental sensors using Docker, Kubernetes, MQTT, Redis, and a Flask API. Simulated sensor pods publish readings such as light, temperature, and humidity to an MQTT broker. Ingestion workers subscribe to MQTT topics, store the latest readings and history in Redis, and an API exposes the data through HTTP endpoints.

This project demonstrates a small distributed monitoring pipeline similar to what could be used for environmental sensing, smart buildings, or embedded sensor networks.

---

## Project Overview

The system simulates multiple IoT sensors deployed across different sites and stations. Each sensor runs as a Kubernetes pod and periodically publishes a JSON reading to MQTT.

Example reading:

```json
{
  "device_id": "humidity-outside-station-01-abc123",
  "site_id": "outside",
  "station_id": "station_01",
  "sensor_type": "humidity",
  "value": 54.25,
  "units": "%",
  "battery": 4.01,
  "status": "ok",
  "timestamp": "2026-05-02T19:14:55.535564+00:00"
}
```

The ingestion worker receives the MQTT message and stores it in Redis using keys such as:

```text
sensor:<device_id>:latest
sensor:<device_id>:history
station:<station_id>:devices
```

The API can then be used to query active devices, latest readings, and historical sensor data.

---

## Architecture

```text
+-------------------+       +-------------+       +--------------------+
| Simulated Sensors | ----> | MQTT Broker | ----> | Ingestion Workers  |
| Kubernetes Pods   |       | Mosquitto   |       | Home / Outside     |
+-------------------+       +-------------+       +--------------------+
                                                            |
                                                            v
                                                     +-------------+
                                                     | Redis       |
                                                     | latest data |
                                                     | history     |
                                                     +-------------+
                                                            |
                                                            v
                                                     +-------------+
                                                     | Flask API   |
                                                     | HTTP routes |
                                                     +-------------+
```

### Main components

| Component          | Purpose                                                            |
| ------------------ | ------------------------------------------------------------------ |
| `sim-sensor`       | Simulates environmental sensors and publishes MQTT messages        |
| `mqtt-broker`      | MQTT broker used for sensor communication                          |
| `ingestion-worker` | Subscribes to MQTT topics and writes readings to Redis             |
| `redis`            | Stores latest readings, history, station device sets, and metadata |
| `iot-api`          | Flask API for querying sensor data                                 |
| Kubernetes         | Runs and connects the distributed services                         |

---

## Technologies Used

* Python
* Flask
* Redis
* MQTT / Mosquitto
* Docker
* Kubernetes
* Minikube

---

## Example MQTT Topic Structure

Sensors publish to MQTT topics using a site/station/sensor hierarchy:

```text
iot/<site_id>/<station_id>/<sensor_type>
```

Examples:

```text
iot/home/station_01/light
iot/home/station_02/temperature
iot/outside/station_01/humidity
iot/outside/station_02/light
```

Useful MQTT wildcard subscriptions:

```text
iot/#              # subscribe to all IoT messages
iot/home/#         # subscribe to all home site messages
iot/outside/#      # subscribe to all outside site messages
iot/+/+/+          # subscribe to site/station/sensor topics with exactly 3 levels after iot
```

Important: `+` matches one topic level. `#` matches all remaining topic levels.

---

## Repository Structure

A possible project structure is:

```text
.
├── sim-sensors/
│   ├── Dockerfile
│   ├── simulated_sensors.py
│   └── requirements.txt
│
├── ingestion-worker/
│   ├── Dockerfile
│   ├── worker.py
│   └── requirements.txt
│
├── iot-api/
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
│
├── k8s/
│   ├── redis.yaml
│   ├── mqtt-broker.yaml
│   ├── api.yaml
│   ├── ingestion-worker.yaml
|   ├── sim-sensor.yaml
│
└── README.md
```

---

## Prerequisites

Make sure the following are installed:

* Docker Desktop
* Minikube
* kubectl
* Python 3.10+ if running services locally

Check your tools:

```bash
docker --version
minikube version
kubectl version --client
```

Start Minikube:

```bash
minikube start
```

Use the Minikube Docker environment so images are built directly inside Minikube:

```bash
eval $(minikube docker-env)
```

On PowerShell, use:

```powershell
minikube -p minikube docker-env --shell powershell | Invoke-Expression
```

---

## Build Docker Images

Build the simulated sensor image:

```bash
docker build -t sim-sensor:latest -f sim-sensors/Dockerfile .
```

Build the ingestion worker image:

```bash
docker build -t ingestion-worker:latest -f ingestion-worker/Dockerfile .
```

Build the API image:

```bash
docker build -t iot-api:latest -f api/Dockerfile .
```

---

## Deploy to Kubernetes

Apply the infrastructure services first:

```bash
kubectl apply -f k8s/redis.yaml
kubectl apply -f k8s/mqtt-broker.yaml
```

Then deploy the ingestion workers:

```bash
kubectl apply -f k8s/ingestion-worker-home.yaml
kubectl apply -f k8s/ingestion-worker-outside.yaml
```

Then deploy the API:

```bash
kubectl apply -f k8s/iot-api.yaml
```

Finally deploy the simulated sensors:

```bash
kubectl apply -f k8s/light-home-station-01.yaml
kubectl apply -f k8s/humidity-outside-station-01.yaml
kubectl apply -f k8s/temp-home-station-02.yaml
```

Check that everything is running:

```bash
kubectl get pods
kubectl get deployments
kubectl get svc
```

---

## Example Sensor Deployment

Example humidity sensor deployment:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: humidity-outside-station-01
spec:
  replicas: 1
  selector:
    matchLabels:
      app: humidity-outside-station-01
  template:
    metadata:
      labels:
        app: humidity-outside-station-01
    spec:
      containers:
        - name: sim-sensor
          image: sim-sensor:latest
          imagePullPolicy: Never
          env:
            - name: MQTT_BROKER
              value: "mqtt-broker"
            - name: MQTT_PORT
              value: "1883"
            - name: SITE_ID
              value: "outside"
            - name: STATION_ID
              value: "station_01"
            - name: SENSOR_TYPE
              value: "humidity"
            - name: PUBLISH_INTERVAL
              value: "2"
            - name: DEVICE_ID
              valueFrom:
                fieldRef:
                  fieldPath: metadata.name
```

The `DEVICE_ID` is automatically set to the Kubernetes pod name, making each replica unique.

---

## Example Ingestion Worker Deployments

You can run separate ingestion workers for different sites.

### Home worker

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ingestion-worker-home
spec:
  replicas: 1
  selector:
    matchLabels:
      app: ingestion-worker-home
  template:
    metadata:
      labels:
        app: ingestion-worker-home
    spec:
      containers:
        - name: ingestion-worker
          image: ingestion-worker:latest
          imagePullPolicy: Never
          env:
            - name: MQTT_BROKER
              value: "mqtt-broker"
            - name: MQTT_PORT
              value: "1883"
            - name: MQTT_TOPIC
              value: "iot/home/#"
            - name: REDIS_HOST
              value: "redis"
            - name: REDIS_PORT
              value: "6379"
```

### Outside worker

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ingestion-worker-outside
spec:
  replicas: 1
  selector:
    matchLabels:
      app: ingestion-worker-outside
  template:
    metadata:
      labels:
        app: ingestion-worker-outside
    spec:
      containers:
        - name: ingestion-worker
          image: ingestion-worker:latest
          imagePullPolicy: Never
          env:
            - name: MQTT_BROKER
              value: "mqtt-broker"
            - name: MQTT_PORT
              value: "1883"
            - name: MQTT_TOPIC
              value: "iot/outside/#"
            - name: REDIS_HOST
              value: "redis"
            - name: REDIS_PORT
              value: "6379"
```

Avoid running one worker subscribed to `iot/#` at the same time as workers subscribed to `iot/home/#` and `iot/outside/#`, because messages could be processed more than once.

---

## Accessing the API

If the API is running as a Kubernetes service, port-forward it to your local machine:

```bash
kubectl port-forward deployment/iot-api 5000:5000
```

Then test it locally:

```bash
curl http://localhost:5000/devices
curl http://localhost:5000/latest
curl http://localhost:5000/stations
```

---

## API Endpoints

### Health check

```http
GET /health
```

Example response:

```json
{
  "status": "ok"
}
```

### List devices

```http
GET /devices
```

Example response:

```json
{
  "count": 3,
  "devices": [
    "humidity-outside-station-01-abc123",
    "light-home-station-01-def456",
    "temp-home-station-02-ghi789"
  ]
}
```

### Latest readings

```http
GET /latest
```

Example response:

```json
{
  "count": 3,
  "readings": [
    {
      "device_id": "humidity-outside-station-01-abc123",
      "site_id": "outside",
      "station_id": "station_01",
      "sensor_type": "humidity",
      "value": 54.25,
      "units": "%",
      "battery": 4.01,
      "status": "ok",
      "timestamp": "2026-05-02T19:14:55.535564+00:00"
    }
  ]
}
```

### Latest reading for one device

```http
GET /latest/<device_id>
```

Example:

```bash
curl http://localhost:5000/latest/humidity-outside-station-01-abc123
```

### History for one device

```http
GET /history/<device_id>
```

Example:

```bash
curl http://localhost:5000/history/humidity-outside-station-01-abc123
```

The history endpoint reads from Redis lists using `LRANGE`, not `GET`.

---

## Redis Data Model

The ingestion worker stores readings in Redis.

### Latest reading

```text
sensor:<device_id>:latest
```

This is usually a Redis string containing JSON.

Read with:

```redis
GET "sensor:<device_id>:latest"
```

### Sensor history

```text
sensor:<device_id>:history
```

This is usually a Redis list containing JSON readings.

Read with:

```redis
LRANGE "sensor:<device_id>:history" 0 -1
```

Read only the newest few entries:

```redis
LRANGE "sensor:<device_id>:history" 0 5
```

Check the length:

```redis
LLEN "sensor:<device_id>:history"
```

### Station device sets

```text
station:<station_id>:devices
```

This stores device IDs belonging to a station.

Read with:

```redis
SMEMBERS "station:station_01:devices"
```

---

## Inspecting Redis

Open a Redis CLI shell:

```bash
kubectl exec -it deployment/redis -- redis-cli
```

List keys:

```redis
KEYS *
```

Find humidity keys:

```redis
KEYS *humidity*
```

Check a key type:

```redis
TYPE "sensor:<device_id>:history"
```

Read latest data:

```redis
GET "sensor:<device_id>:latest"
```

Read history data:

```redis
LRANGE "sensor:<device_id>:history" 0 10
```

Clear Redis during development:

```redis
FLUSHALL
```

Only use `FLUSHALL` if you are okay deleting all project data.

---

## Viewing Logs

Check sensor logs:

```bash
kubectl logs deployment/humidity-outside-station-01 --tail=50
kubectl logs deployment/light-home-station-01 --tail=50
kubectl logs deployment/temp-home-station-02 --tail=50
```

Check ingestion worker logs:

```bash
kubectl logs deployment/ingestion-worker-home --tail=100
kubectl logs deployment/ingestion-worker-outside --tail=100
```

Check API logs:

```bash
kubectl logs deployment/iot-api --tail=100
```

Useful debug print in sensor code:

```python
print("Publishing reading:", reading, flush=True)
```

Useful debug print in worker code:

```python
print("Received MQTT payload:", payload, flush=True)
```

---

## Updating Code in Kubernetes

When you change Python code, Kubernetes will not automatically see the change. Rebuild the Docker image and restart the Deployment.

Example for simulated sensors:

```bash
eval $(minikube docker-env)
docker build -t sim-sensor:latest ./sim-sensors
kubectl rollout restart deployment humidity-outside-station-01
kubectl rollout restart deployment light-home-station-01
kubectl rollout restart deployment temp-home-station-02
```

Example for ingestion worker:

```bash
eval $(minikube docker-env)
docker build -t ingestion-worker:latest ./ingestion-worker
kubectl rollout restart deployment ingestion-worker-home
kubectl rollout restart deployment ingestion-worker-outside
```

Example for API:

```bash
eval $(minikube docker-env)
docker build -t iot-api:latest ./iot-api
kubectl rollout restart deployment iot-api
```

Watch rollout status:

```bash
kubectl rollout status deployment/iot-api
kubectl get pods -w
```

---

## Common Troubleshooting

### Dockerfile not found

If you see:

```text
failed to read dockerfile: open Dockerfile: no such file or directory
```

You are probably building from the wrong directory. Use the folder containing the Dockerfile:

```bash
docker build -t sim-sensor:latest ./sim-sensors
```

not:

```bash
docker build -t sim-sensor:latest .
```

unless the Dockerfile is in the project root.

---

### Sensor still reports the wrong units

If humidity shows `lux`, check that your code uses `SENSOR_TYPE` when assigning units.

Good example:

```python
def get_units(sensor_type):
    if sensor_type == "light":
        return "lux"
    if sensor_type == "humidity":
        return "%"
    if sensor_type == "temperature":
        return "C"
    return "unknown"
```

Then construct the reading using:

```python
"sensor_type": SENSOR_TYPE,
"units": get_units(SENSOR_TYPE)
```

Do not hardcode:

```python
"sensor_type": "light",
"units": "lux"
```

---

### Humidity pod is running but no humidity keys appear in Redis

Check the MQTT subscription topic. If the worker subscribes only to:

```text
iot/home/#
```

then it will not receive messages from:

```text
iot/outside/station_01/humidity
```

Use the correct worker topic:

```text
iot/outside/#
```

or use this while debugging:

```text
iot/#
```

---

### Redis `WRONGTYPE` error

If you run:

```redis
GET "sensor:<device_id>:history"
```

and see:

```text
WRONGTYPE Operation against a key holding the wrong kind of value
```

that means the history key is not a string. It is probably a Redis list.

Use:

```redis
LRANGE "sensor:<device_id>:history" 0 -1
```

Use `GET` only for `:latest` keys.

---

### Old devices still appear in `/devices`

Redis may still contain stale device IDs from old pods.

During development, clear Redis:

```bash
kubectl exec -it deployment/redis -- redis-cli FLUSHALL
```

Then restart the active services:

```bash
kubectl rollout restart deployment ingestion-worker-home
kubectl rollout restart deployment ingestion-worker-outside
kubectl rollout restart deployment humidity-outside-station-01
kubectl rollout restart deployment light-home-station-01
kubectl rollout restart deployment temp-home-station-02
```

---


Port-forward API:

```bash
kubectl port-forward deployment/iot-api 5000:5000
```

Port-forward Redis if needed:

```bash
kubectl port-forward deployment/redis 6379:6379
```

---

## Possible Extensions

This project can be expanded in several ways:

* Add a lightweight web dashboard
* Add device heartbeat/offline detection
* Deploy on AWS EKS
* Replace simulated sensors with real embedded hardware
* Add authentication to the API
* Add anomaly detection for unusual readings

---

## Project Summary

This project demonstrates a distributed IoT data pipeline using simulated environmental sensors. Kubernetes runs each service independently, MQTT handles message passing, Redis stores the latest and historical data, and a Flask API exposes the system state.

