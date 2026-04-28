# ds-akincai-final-project
Final Project for ENGR-E 510

Still plan to do this just no enough time
Will keep updated with any changes to the project
Project Plan - IoT environmental monitoring platform 
- Simulated sensors - measures temp, light level, air quality, battery level 
- MQTT Broker - recieve published sensor messages and distribute them to subscribers.
- Processing - Backend service subscribes to MQTT topics, parse sensor readings, check for anomalies, then update Redis
- Use Redis as the storage
    1. Stores lastest reading per device, offline/online status, alerts, some readings calculations
- Dashboard service - lightweight frontend that displays
    1. Current device readings
    2. last seen timestamp
    3. alerts
    4. Sensor status
- Each service will run in its own container and Kubernetes manages these deployments, scaling, and communication. 
