import pandas as pd
import json
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

# Load server measurements
data = pd.read_csv(
    "data/ServerMachineDataset/test/machine-1-1.txt",
    header=None
)

# Load actual anomaly labels
labels = pd.read_csv(
    "data/ServerMachineDataset/test_label/machine-1-1.txt",
    header=None
)[0]

# Create features using previous observations
features = pd.concat([
    data.shift(1),
    data.shift(1).rolling(10).mean(),
    data.shift(1).rolling(10).std()
], axis=1)

features.columns = [
    f"feature_{i}" for i in range(features.shape[1])
]

# Target: anomaly in the next 10 observations
target = labels.shift(-1).iloc[::-1].rolling(10, min_periods=10).max().iloc[::-1]

# Remove incomplete rows
dataset = features.copy()
dataset["target"] = target
dataset = dataset.dropna()

X = dataset.drop("target", axis=1)
y = dataset["target"].astype(int)

# Split data in chronological order
split = int(len(dataset) * 0.70)

X_train = X.iloc[:split]
X_test = X.iloc[split:]

y_train = y.iloc[:split]
y_test = y.iloc[split:]

# Train prediction model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)

# Predict upcoming anomalies
predictions = model.predict(X_test)
# Save predictions as JSON
os.makedirs("backend", exist_ok=True)

results = []

for i, prediction in enumerate(predictions):
    results.append({
        "record_id": int(i + 1),
        "predicted_anomaly": int(prediction),
        "actual_anomaly": int(y_test.iloc[i])
    })

with open("backend/predictions.json", "w") as file:
    json.dump(results, file, indent=4)

print("\nPredictions saved to backend/predictions.json")

# Display results
print("FAULTLENS AI - EARLY WARNING SYSTEM")
print("-----------------------------------")

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

print("\nPrediction Results:")
print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

print("Early warning analysis completed!")