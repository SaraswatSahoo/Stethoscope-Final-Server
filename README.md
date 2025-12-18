FINAL AI STETHOSCOPE MODEL
--------------------------
INPUT (from ESP32):
- heart_detect (bool)
- lung_detect (bool)
- heart_rms
- lung_rms
- dominant_frequency

OUTPUT:
- Normal
- Pneumonia
- TB
- Asthma
- COPD

Arrhythmia:
- NOT frequency-only
- Requires ECG / PCG timing model

Run:
python -m uvicorn scripts.app_tflite:app --port 8000
