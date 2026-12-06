# Industrial Edge AI – S7-1500 Anomaly Detection Pipeline

Reaaliaikainen teollisuusautomaation ja Edge AI -analytiikan integraatio, joka yhdistää Siemens S7-1500 -logiikan (PLCSIM Advanced) OPC UA:n ja Node-REDin kautta MQTT-viestinvälittimeen sekä Python-pohjaiseen Z-score-poikkeamantunnistukseen.

## Arkkitehtuuri
![Grafana visualisaatio](docs/grafana-anomaly-detection.png)
![Sim-asetukset](docs/plc_sim_advanced.png)
![Siemens-ohjelma](docs/siemens-nakyma.png)
![Siemens-motordata-blokki](docs/siemens_motordata.png)
![Edge AI poikkeamantunnistus terminaalissa](docs/edge_ai_terminal.png)
![Node-RED työnkulku](docs/nodered_flow.png)

```text
[Siemens S7-1500 PLC]
   │  OPC UA (Read: Temperature, Vibration, Current | Write: SimulateFault)
   ▼
[Node-RED (Docker)]
   │  JSON-muotoilu & kaksisuuntainen vikasimuloinnin ohjaus
   ▼
[MQTT Broker (127.0.0.1:1883)]
   ├──► Topic: factory/motor1/sensors  ──► [Python Edge AI Detector (Z-Score)]
   └──◄ Topic: factory/motor1/alerts   ◄── (Poikkeamahälytykset & Z-score)

   Projektin rakenne
edge_ai_detector.py – Python-skripti, joka tilaa factory/motor1/sensors -aiheen, oppii moottorin normaalitilan keskiarvon ja keskihajonnan 20 ensimmäisen näytteen aikana ja julkaisee poikkeamahälytykset aiheeseen factory/motor1/alerts.

nodered_flow.json – Node-RED-työnkulku (OPC UA luku/kirjoitus, vikasimuloinnin ohjausnapit ja MQTT-julkaisu).

requirements.txt – Tarvittavat Python-riippuvuudet (paho-mqtt, numpy, scikit-learn).

MQTT-viestirakenne
Sensoridata (factory/motor1/sensors):

JSON
{
  "temperature": 60.13,
  "vibration": 1.213,
  "current": 15.052,
  "fault_simulated": false,
  "timestamp": "2026-12-06T16:15:22.963Z"
}
Edge AI -hälytys (factory/motor1/alerts):

JSON
{
  "motor_id": "motor1",
  "anomaly_detected": true,
  "z_score": 61.77,
  "sensors": {
    "temperature": 78.34,
    "vibration": 4.584,
    "current": 19.136
  },
  "plc_fault_flag": true,
  "timestamp": "2026-12-06T16:15:22.963Z"
}
Käyttöönotto
PLC & OPC UA: Käynnistä PLCSIM Advanced (192.168.0.1:4840) ja varmista, että "MotorData"-tietokanta (Temperature, Vibration, Current, SimulateFault) on käytössä.

Node-RED: Tuo nodered_flow.json Node-REDiin (Import), tarkista OPC UA- ja MQTT-yhteyksien osoitteet ja paina Deploy.

Python Edge AI:

PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python edge_ai_detector.py
Testaus
Varmista, että Node-REDissä on Palauta normaaliksi (fault_simulated: false) aktiivisena.

Odota 20 sekuntia, kun skripti kerää normaalin ajon opetusnäytteet (Z-Score ~ 0.2–2.5).

Paina Node-REDissä Simuloi vika -painiketta — arvot nousevat vikatilaan (~78 °C, ~4.6 mm/s, ~19 A), Z-Score nousee yli 60 ja järjestelmä laukaisee välittömän [HÄLYTYS (VIKA)]-ilmoituksen.



Jatkokehitys
Suljetun silmukan ohjaus: factory/motor1/alerts -aiheen tilaaminen Node-REDissä automaattista pysäytystä tai hälytyskuittausta varten.

Reaaliaikainen operaattorin kojelauta (Node-RED Dashboard).


### Tallennus ja päivitys GitHubiin
Kun olet tallentanut `README.md`-tiedoston kansioon, päivitä se GitHubiin näillä kolmella komennolla:

```powershell
git add README.md
git commit -m "Add project documentation in README.md"
git push
