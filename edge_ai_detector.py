import json
import numpy as np
import paho.mqtt.client as mqtt

BROKER_HOST = "127.0.0.1"
BROKER_PORT = 1883
TOPIC_SENSORS = "factory/motor1/sensors"
TOPIC_ALERTS = "factory/motor1/alerts"

TRAINING_SAMPLES = 20
training_data = []
mean_vals = None
std_vals = None
is_trained = False

def on_connect(client, userdata, flags, reason_code, properties=None):
    print(f"Yhdistetty MQTT-brokeriin ({BROKER_HOST}:{BROKER_PORT})")
    client.subscribe(TOPIC_SENSORS)
    print(f"Kerätään {TRAINING_SAMPLES} normaalin ajon näytettä mallin opetukseen...")

def on_message(client, userdata, msg):
    global mean_vals, std_vals, is_trained

    try:
        data = json.loads(msg.payload.decode("utf-8"))
        features = np.array([
            float(data["temperature"]),
            float(data["vibration"]),
            float(data["current"])
        ])
    except (KeyError, ValueError, json.JSONDecodeError) as e:
        print(f"Virheellinen viesti: {e}")
        return

    # Vaihe 1: Opetetaan normaalitilan keskiarvo ja hajonta
    if not is_trained:
        if data.get("fault_simulated", False):
            print("Odotetaan normaalitilaa mallin opetusta varten (fault_simulated=true)...")
            return

        training_data.append(features)
        print(f"Opetusnäyte {len(training_data)}/{TRAINING_SAMPLES}: {features.tolist()}")

        if len(training_data) >= TRAINING_SAMPLES:
            arr = np.array(training_data)
            mean_vals = np.mean(arr, axis=0)
            # Varmistetaan minimihajonta, ettei jako nollalla ole mahdollista
            std_vals = np.maximum(np.std(arr, axis=0), [0.5, 0.05, 0.2])
            is_trained = True
            print("\n--- Edge AI -malli opetettu! Valvonta käynnissä. ---\n")
        return

    # Vaihe 2: Lasketaan Z-score (kuinka monta keskihajontaa arvo poikkeaa normaalista)
    z_scores = np.abs((features - mean_vals) / std_vals)
    max_z = round(float(np.max(z_scores)), 2)
    is_anomaly = bool(max_z > 4.0)  # Normaali ajo: Z ~ 0.1–2.0 | Vika: Z > 15.0

    status = "HÄLYTYS (VIKA)" if is_anomaly else "NORMAALI"
    print(
        f"[{status}] T={features[0]}°C | Vib={features[1]} mm/s | "
        f"I={features[2]} A | Z-Score={max_z}"
    )

    alert_payload = {
        "motor_id": "motor1",
        "anomaly_detected": is_anomaly,
        "z_score": max_z,
        "sensors": {
            "temperature": float(features[0]),
            "vibration": float(features[1]),
            "current": float(features[2])
        },
        "plc_fault_flag": data.get("fault_simulated", False),
        "timestamp": data.get("timestamp")
    }
    client.publish(TOPIC_ALERTS, json.dumps(alert_payload))

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER_HOST, BROKER_PORT, 60)
client.loop_forever()