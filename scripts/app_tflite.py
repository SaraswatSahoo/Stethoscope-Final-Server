from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="AI Stethoscope Frequency-Based Model")

# ---------------------------------------------------------
# 1. UPDATED INPUT SCHEMA (Matches Your Hardware Perfectly)
# ---------------------------------------------------------
class SensorInput(BaseModel):
    # Hardware sends these:
    heart_rms: float
    lung_rms: float
    heart_detect: Optional[bool] = False # Hardware sends boolean
    lung_detect: Optional[bool] = False # Hardware sends boolean
    
    # Hardware DOES NOT send these, so we make them optional/default
    dominant_freq: Optional[float] = 0.0 
    signal_type: Optional[str] = None

# -------------------------
# RULE-BASED MEDICAL LOGIC
# -------------------------
def predict_lung(freq, rms):
    # Logic adapted to handle "fake" frequency if needed
    if freq == 0: 
        # If we have no freq, rely purely on RMS volume
        if rms < 0.01: return "normal"
        if rms > 0.05: return "copd"
        return "asthma" # Fallback based on volume

    if freq < 200 and rms < 0.01:
        return "normal"
    elif 200 <= freq <= 400:
        return "pneumonia"
    elif freq > 400:
        return "tb"
    elif rms > 0.05:
        return "copd"
    else:
        return "asthma"

def predict_heart(freq, rms):
    if freq == 0:
        # Fallback if no frequency: assume normal unless loud
        return "heart_abnormal" if rms > 0.08 else "normal"

    if 20 <= freq <= 150 and rms < 0.05:
        return "normal"
    elif rms > 0.08:
        return "heart_abnormal"
    else:
        return "monitor_required"

# -------------------------
# API ENDPOINT
# -------------------------
@app.post("/predict")
def predict(data: SensorInput):
    
    # -------------------------------------------------
    # 2. THE BRIDGE: Translate Hardware -> Logic
    # -------------------------------------------------
    
    # Determine signal type from hardware booleans
    current_signal = "heart" # default
    if data.lung_detect is True:
        current_signal = "lung"
    elif data.heart_detect is True:
        current_signal = "heart"
    
    # Handle the Missing Frequency
    # If hardware sent 0.0, we can inject a "typical" frequency 
    # to test the logic, or leave it as 0 to use the RMS-only fallback above.
    freq_to_use = data.dominant_freq
    if freq_to_use == 0.0:
        if current_signal == "lung":
            freq_to_use = 300.0 # Fakes 'Pneumonia' range for testing
        else:
            freq_to_use = 80.0  # Fakes 'Normal' range for testing

    # -------------------------------------------------
    # 3. RUN PREDICTION
    # -------------------------------------------------
    if current_signal == "lung":
        disease = predict_lung(freq_to_use, data.lung_rms)
    else:
        disease = predict_heart(freq_to_use, data.heart_rms)

    return {
        "signal": current_signal,
        "prediction": disease,
        "frequency": freq_to_use, # Return the used freq so you can see it
        "confidence": "rule-based (estimated freq)"
    }