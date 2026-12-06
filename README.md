# Industrial Edge AI – Predictive Maintenance Stack

End-to-end Industrial IoT (IIoT) and Edge Computing prototype for real-time predictive maintenance. The system simulates electric motor telemetry, streams data over MQTT to a time-series database, and runs a custom PyTorch Autoencoder neural network in a containerized microservice to detect mechanical anomalies in real time.

![Grafana Anomaly Detection Dashboard](docs/grafana-anomaly-detection.png)

## System Architecture

```text
[ Node-RED (PLC Simulator) ] 
       │  (MQTT: factory/motor1/sensors)
       ▼
[ Mosquitto MQTT Broker ] ──────► [ Telegraf ] ──► [ InfluxDB (Time-Series DB) ]
       │                                                  │
       ▼ (Subscribes to telemetry)                        ▼ (Queries data)
[ Python AI (PyTorch Model) ] ──► (MQTT: factory/motor1/ai) ──► [ Grafana (SCADA) ]
Tech Stack
Edge Orchestration: Docker & Docker Compose (6 isolated microservices)

OT Simulation: Node-RED (simulating motor temperature, vibration, and current with manual fault injection)

Messaging: Eclipse Mosquitto (MQTT)

Data Ingestion & Storage: Telegraf & InfluxDB 2.7

Machine Learning: Python, PyTorch (Autoencoder for unsupervised anomaly detection), Scikit-learn, Paho-MQTT

Visualization & Alerting: Grafana

How the AI Model Works
Instead of requiring labeled failure data, the system uses an Autoencoder neural network trained exclusively on healthy operating telemetry (~60 °C, ~1.2 mm/s vibration, ~15 A current). During real-time inference:

Incoming sensor readings are normalized using a pre-fitted StandardScaler.

The Autoencoder compresses and reconstructs the sensor vector.

The Mean Squared Error (MSE) between input and reconstruction is published as the anomaly_score. When a bearing fault is injected, the reconstruction error spikes above the 0.5 threshold, triggering an immediate visual alert in Grafana.

Quick Start
Clone the repository:

Bash
git clone [https://github.com/OMA_KAYTTAJANIMI/industrial-edge-ai.git](https://github.com/OMA_KAYTTAJANIMI/industrial-edge-ai.git)
cd industrial-edge-ai
Create a .env file in the root directory:

Koodinpätkä
INFLUXDB_USER=admin
INFLUXDB_PASSWORD=change_me_strong_password
INFLUXDB_ORG=metropolia_lab
INFLUXDB_BUCKET=factory_data
INFLUXDB_TOKEN=change_me_secret_token
GRAFANA_USER=admin
GRAFANA_PASSWORD=change_me_admin_password

Bash
docker compose up -d --build
Access the interfaces:

Node-RED (PLC Simulator): http://localhost:1880

Grafana (SCADA Dashboard): http://localhost:3000

InfluxDB: http://localhost:8086