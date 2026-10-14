import joblib
import numpy as np
from pathlib import Path

class FloodPredictor:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.info = None
        self.model_dir = Path(__file__).parent
        self.load_model()

    def load_model(self):
        model_path = self.model_dir / "flood_model.pkl"
        scaler_path = self.model_dir / "flood_scaler.pkl"
        info_path = self.model_dir / "model_info.pkl"
        if model_path.exists():
            self.model = joblib.load(model_path)
            self.scaler = joblib.load(scaler_path)
            self.info = joblib.load(info_path)
        return self.model

    def predict(self, features: dict) -> dict:
        rainfall = features.get("rainfall_mm", 0)
        drainage_stress = features.get("drainage_stress", 0)
        elevation = features.get("elevation", 200)
        slope = features.get("slope", 2.0)
        imperviousness = features.get("imperviousness", 0.6)
        historical_floods = features.get("historical_floods", 1)

        X = np.array([[rainfall, drainage_stress, elevation, slope, imperviousness, historical_floods]])

        if self.model and self.scaler:
            X_scaled = self.scaler.transform(X)
            probability = float(self.model.predict_proba(X_scaled)[0][1])
            model_name = self.info.get("model_name", "ML Model")
        else:
            score = 0
            if rainfall > 50: score += 0.3
            if rainfall > 100: score += 0.2
            if drainage_stress > 0.7: score += 0.3
            if elevation < 210: score += 0.2
            probability = min(score, 1.0)
            model_name = "rule-based"

        if probability > 0.7:
            severity = "critical"
        elif probability > 0.5:
            severity = "high"
        elif probability > 0.3:
            severity = "medium"
        else:
            severity = "low"

        return {
            "probability": round(probability, 3),
            "severity": severity,
            "confidence": round(0.85 + probability * 0.1, 3),
            "model_used": model_name
        }

predictor = FloodPredictor()
