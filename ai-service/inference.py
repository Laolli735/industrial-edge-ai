import json
import time
import torch
import numpy as np
import joblib
import paho.mqtt.client as mqtt
from train_model import MotorAutoencoder

# Ladataan opetettu malli ja skaalain
scaler = joblib.load("scaler.pkl")
model = MotorAutoencoder()
model.load_state_dict(torch.load("model.pth", weights_only=True))
model.eval()

BROKER = "mosquitto"
SUB_TOPIC = "factory/motor1/sensors"
PUB_TOPIC = "factory/motor1/ai"

def on_connect(client, userdata, flags, reason_code, properties):
    print("AI-kontti yhdistetty MQTT-brokeriin!")
    client.subscribe(SUB_TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        features = np.array([[payload["temp"], payload["vibration"], payload["current"]]])
        scaled = scaler.transform(features)
        tensor_in = torch.tensor(scaled, dtype=torch.float32)

        with torch.no_grad():
            reconstructed = model(tensor_in)
            # Lasketaan virhe (Anomaly Score): mitä suurempi luku, sitä sairaampi kone
            mse = torch.mean((tensor_in - reconstructed) ** 2).item()

        result = {
            "anomaly_score": round(mse, 4),
            "status": 1 if mse > 0.5 else 0  # 0 = OK, 1 = HÄLYTYS
        }
        client.publish(PUB_TOPIC, json.dumps(result))
    except Exception as e:
        print(f"Virhe datan käsittelyssä: {e}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

while True:
    try:
        client.connect(BROKER, 1883, 60)
        client.loop_forever()
    except Exception:
        print("Odotetaan MQTT-brokerin käynnistymistä...")
        time.sleep(3)