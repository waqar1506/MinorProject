import sys
import os
import numpy as np
import joblib

backend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend')
sys.path.insert(0, backend_path)

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler

np.random.seed(42)
N = 5000

# Features: rainfall_mm, drainage_stress, elevation, slope, imperviousness, historical_floods
rainfall = np.random.exponential(30, N)
drainage_stress = np.clip(np.random.beta(2, 5, N), 0, 1)
elevation = np.random.normal(215, 15, N)
slope = np.random.exponential(3, N)
imperviousness = np.clip(np.random.beta(3, 3, N), 0, 1)
historical_floods = np.random.poisson(1.5, N)

# Label logic: flood occurs when rainfall high + drainage stress high + low elevation
flood_prob = (
    0.35 * (rainfall / 150).clip(0, 1) +
    0.30 * drainage_stress +
    0.20 * (1 - ((elevation - 180) / 60).clip(0, 1)) +
    0.10 * imperviousness +
    0.05 * (historical_floods / 5).clip(0, 1)
)
labels = (flood_prob + np.random.normal(0, 0.08, N) > 0.5).astype(int)

X = np.column_stack([rainfall, drainage_stress, elevation, slope, imperviousness, historical_floods])
y = labels

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Random Forest
rf = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
rf.fit(X_train_scaled, y_train)
rf_acc = accuracy_score(y_test, rf.predict(X_test_scaled))

# Gradient Boosting
gb = GradientBoostingClassifier(n_estimators=100, max_depth=5, random_state=42)
gb.fit(X_train_scaled, y_train)
gb_acc = accuracy_score(y_test, gb.predict(X_test_scaled))

print(f"Random Forest accuracy: {rf_acc:.4f}")
print(f"Gradient Boosting accuracy: {gb_acc:.4f}")

best_model = rf if rf_acc >= gb_acc else gb
best_name = "RandomForest" if rf_acc >= gb_acc else "GradientBoosting"
print(f"Best model: {best_name}")

model_dir = os.path.join(backend_path, 'ml')
os.makedirs(model_dir, exist_ok=True)

joblib.dump(best_model, os.path.join(model_dir, 'flood_model.pkl'))
joblib.dump(scaler, os.path.join(model_dir, 'flood_scaler.pkl'))
joblib.dump({
    'features': ['rainfall_mm', 'drainage_stress', 'elevation', 'slope', 'imperviousness', 'historical_floods'],
    'model_name': best_name,
    'accuracy': max(rf_acc, gb_acc)
}, os.path.join(model_dir, 'model_info.pkl'))

print(f"Model saved to {model_dir}")
print(classification_report(y_test, best_model.predict(X_test_scaled)))
