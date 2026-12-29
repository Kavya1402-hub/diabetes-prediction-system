from functools import lru_cache
from pathlib import Path
import joblib, numpy as np

FIELDS = ["pregnancies", "glucose", "blood_pressure", "skin_thickness", "insulin", "bmi", "pedigree", "age"]
MODEL = Path(__file__).with_name("model.joblib")

@lru_cache
def load():
    return joblib.load(MODEL)  # only ever load a file you trained yourself

def predict(values):
    row = [[np.nan if values.get(f) is None else float(values[f]) for f in FIELDS]]
    p = float(load().predict_proba(row)[0][1])
    risk = "Lower" if p < 0.33 else "Moderate" if p < 0.66 else "Higher"
    return {"probability": round(p * 100, 1), "risk": risk,
            "result": "Diabetes indicated" if p >= 0.5 else "Diabetes not indicated"}
