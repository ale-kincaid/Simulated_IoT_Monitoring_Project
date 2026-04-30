import os 
import json
import paho.mqtt.client as mqtt

MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt_broker")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

MQTT_TOPIC = os.getenv("MQTT_TOPIC", "iot/home/+/+/telemetry") 

