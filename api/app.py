import os 
import json 
import redis
from flask import Flask, jsonify

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

app = Flask(__name__) 

@app.route("/health")
def health(): 
    return jsonify({
        "status": "Ok", 
        "service": "iot-api"
    })

@app.route("/devices")
def get_devices(): 
    devices = list(r.smembers("devices"))
    return jsonify({
        "count": len(devices), 
        "devices": devices
    })
    
@app.route("/devices/<device_id>/latest")
def get_latest(device_id): 
    key = f"sensor:{device_id}:latest"
    data = r.get(key) 
    
    if data is None: 
        return jsonify({
            "error": "device not found",
            "device_id": device_id
        }), 404
        
    return jsonify(json.loads(data))

@app.route("/devices/<device_id>/history")
def get_history(device_id): 
    key = f"sensor:{device_id}:history"
    
    readings = r.lrange(key, 0, 99) 
    
    return jsonify({
        "device_id": device_id, 
        "count": len(readings), 
        "history":[json.loads(reads) for reads in readings]
    })
    
@app.route("/stations/<station_id>/devices")
def get_station_devices(station_id): 
    key = f"station:{station_id}:devices"
    devices = list(r.smembers(key))
    
    return jsonify({
        "station_id": station_id,
        "count": len(devices), 
        "devices": devices
    })
    
    
@app.route("/summary")
def get_summary(): 
    devices = list(r.smembers("devices"))
    summary = [] 
    
    for device_id in devices: 
        latest_key = f"sensor:{device_id}:latest"
        data = r.get(latest_key)
        
        if data is not None: 
            reading = json.loads(data)
            summary.append({
                "device_id": reading.get("device_id"), 
                "station_id": reading.get("station_id"),
                "sensor_type": reading.get("sensor_type"),
                "value": reading.get("value"),
                "unit": reading.get("units"),
                "timestamp": reading.get("timestamp"),
                "status": reading.get("status"),
                "battery": reading.get("battery")
            })
            
    return jsonify({
        "device_count": len(devices), 
        "readings": summary
    })
        
        
    
if __name__ == "__main__": 
    app.run(host="0.0.0.0", port=5000)