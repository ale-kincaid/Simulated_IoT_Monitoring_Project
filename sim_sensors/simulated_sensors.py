import os
import time 
import json 
import random 
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

# Configuration 
MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt-broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

DEVICE_ID = os.getenv("DEVICE_ID", "light_sensor_01")
STATION_ID = os.getenv("STATION_ID", "station_01")
SITE_ID = os.getenv("SITE_ID", "home_1")
SENSOR_TYPE = os.getenv("SENSOR_TYPE", "light") 

PUBLISH_INTERVAL = int(os.getenv("PUBLISH_INTERVAL", "5"))
TOPIC = f"iot/{SITE_ID}/{STATION_ID}/{DEVICE_ID}/telemetry"


# choose sensor 
def generate_sensor(sensor_type): 
    current_hour = datetime.now().hour
    
    if sensor_type == "light": 
        if 7 <= current_hour <= 19: 
            # daytime light level in lux 
            return round(random.uniform(100.0, 20000.0), 2), "lux"
        else: 
            # nighttime light levels in lux 
            return round(random.uniform(0.1, 10.0), 2), "lux"
        
    elif sensor_type == "temperature": 
        return round(random.uniform(10.0, 30.0), 2), "c" 
    
    elif sensor_type == "humidity": 
        return round(random.uniform(30.0, 50.0), 2), "%" 
    
    else: 
        return round(random.uniform(0.0, 1.0), 2), "unknown" 

def generate_battery_voltage(): 
    # simulates battery voltage of a small sensor 
    return round(random.uniform(3.4, 4.2), 2) 

def build_payload(): 
    value, unit = generate_sensor(SENSOR_TYPE)
    # buid json-compatible Python dictionary representing a sensor reading 
    return { 
            "device_id":  DEVICE_ID,
            "station_id": STATION_ID,
            "site_id": SITE_ID, 
            "sensor_type": SENSOR_TYPE, 
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "value" : value,
            "units" : unit, 
            "battery" : generate_battery_voltage(), 
            "status" : "ok" 
    }
    
# MQTT Connection Check 
def on_connect(client, userdata, flags, rc): 
    # runs when sensor connects to MQTT Broker 
    if rc == 0: 
        print("Connected to MQTT broker successfully") 
    else: 
        print(f"Failed to connect to MQTT broker. Return code: {rc}")
    
# main loop 
def main(): 
    print(f"Starting simulated sensor: {DEVICE_ID}")
    print(f"MQTT Broker: {MQTT_BROKER}:{MQTT_PORT}")
    print(f"Publishing topic: {TOPIC}")
    
    client = mqtt.Client() 
    client.on_connect = on_connect
    
    client.connect(MQTT_BROKER, MQTT_PORT) 
    client.loop_start() 
    
    while True: 
        payload = build_payload() 
        payload_json = json.dumps(payload)
        
        client.publish(TOPIC, payload_json)
        
        print(f"Published to topic: {TOPIC}: {payload_json}")
        
        time.sleep(PUBLISH_INTERVAL)
        
if __name__ == "__main__": 
    main() 