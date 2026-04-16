# ds-akincai-final-project
Final Project for ENGR-E 510

Project Plan - IoT environmental monitoring platform 
- Simulated sensors - measures temp, light level, air quality, battery level 
- Recieves sensor readings through an API - Ingestion API - Containerized service on Kubernetes or other? 
- Places readings into a queue
- Processes with worker services
- Stores current device state and alerts
- saves raw historical data
- shows everything on a dashboard

Ingestion API - Containerized service on Kubernetes
- Validate incoming sensor payloads
- authenticate device
- add metadata
- send message to SQS
- return success/failure

Queue - Amazon SQS 

Worker/processing service - Run multiple worker pods in Kubernetes 
- Pull messages from sqs
- compute averages
- detect anomalies
- compare readings to thresholds
- generate alerts
- update device state in Redis

Dashboard/front end 
- Device list
- latest readings
- alerts
- charts for readings

