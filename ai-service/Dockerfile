FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY train_model.py inference.py ./

# Opetetaan malli suoraan kontin rakennusvaiheessa
RUN python train_model.py

CMD ["python", "-u", "inference.py"]