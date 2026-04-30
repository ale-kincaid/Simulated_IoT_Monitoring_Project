import os 
import json
import redis 
import paho.mqtt.client as mqtt

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt_broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

MQTT_TOPIC = os.getenv("MQTT_TOPIC", "iot/home/+/+/telemetry") 

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

r = redis.Redis(
    host=REDIS_HOST, 
    port=REDIS_PORT, 
    decode_responses=True
)

# make sure payload is valid for storing into redis 
def validate_payload(data): 
    valid_fields = [ 
                    "device_id", 
                    "station_id", 
                    "site_id", 
                    "sensor_type", 
                    "timestamp", 
                    "value", 
                    "units", 
                    "status"
                    ]
    for field in valid_fields: 
        if field not in data: 
            return False, f"Missing field: {field}"
    return True, "OK"

# store data to redis
def store_reading(data): 
    device_id = data["device_id"]
    station_id = data["station_id"]
    
    latest_key = f"sensor:{device_id}:latest"
    history_key = f"sensor:{device_id}:history"
    station_key = f"station:{station_id}:devices"
    
    reading_json = json.dumps(data)
    
    # store latest reading 
    r.set(latest_key, reading_json)
    
    # store recent history 
    r.lpush(history_key, reading_json)
    
    # show only the 100 most recent readings 
    r.ltrim(history_key, 0, 99) 
    
    # track known devices
    r.sadd("devices", device_id)
    
    # track devices by station 
    r.sadd(station_key, device_id) 

    
# connect to broker 
def on_connect(client, userdata, flags, rc): 
    if rc == 0: 
        print(f"Worker connect to broker {MQTT_BROKER}")
        client.subscribe(MQTT_TOPIC) 
        print(f"Worker subscribed to topic {MQTT_TOPIC}")
    else: 
        print(f"Worker could not connect to broker. Return code: {rc}")

# callback when message has been received on a topic client subscribes to
def on_message(client, userdata, msg): 
    try: 
        topic = msg.topic
        payload = msg.payload.decode("utf-8")
        data = json.loads(payload)
        
        valid, reason = validate_payload(data)
        if not valid: 
            print(f"Invalid paylod from topic {topic}: {reason}")
            return 
        
        store_reading(data) 
        print(f"Stored reading from {data['device_id']}: {data['value']} {data['units']}")
        
        # print(f"Received json MQTT Message")
        # print(f"Topic: {topic}")
        # print(f"Payload: {data}")
        
    except json.JSONDecodeError: 
        print("Invalid JSON message") 
        print(f"Raw payload message: {msg.payload}")
        
    except Exception as e: 
        print(f"Error processing message: {msg}")
        
def main(): 
    print("Starting ingestion worker")
    print(f"MQTT Broker: {MQTT_BROKER}")
    print(f"MQTT Topic: {MQTT_TOPIC}")
    print(f"Redis: {REDIS_HOST}:{REDIS_PORT}")
    
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    
    client.connect(MQTT_BROKER, MQTT_PORT, 60) 
    
    client.loop_forever() 
    
if __name__ == "__main__": 
    main() 