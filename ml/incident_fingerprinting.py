
import pandas as pd
import json
import os

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Load server data
data = pd.read_csv(
    "data/ServerMachineDataset/test/machine-1-1.txt",
    header=None
)

# Load ML predictions
with open("backend/predictions.json", "r") as file:
    predictions = json.load(file)

# Recreate the feature data used by the prediction model
previous = data.shift(1)
average = data.shift(1).rolling(10).mean()
variation = data.shift(1).rolling(10).std()

features = pd.concat(
    [previous, average, variation],
    axis=1
)

features.columns = [
    f"feature_{i}" for i in range(features.shape[1])
]
labels = pd.read_csv(
    "data/ServerMachineDataset/test_label/machine-1-1.txt",
    header=None
)

future_labels = labels.shift(-1)
target = future_labels.iloc[::-1].rolling(
    10, min_periods=10
).max().iloc[::-1]

dataset = features.copy()
dataset["target"] = target
dataset = dataset.dropna()

features = dataset.drop("target", axis=1)

split = int(len(dataset) * 0.70)
X_test = features.iloc[split:]

# Select records predicted as anomalies
anomaly_ids = [
    item["record_id"] - 1
    for item in predictions
    if item["predicted_anomaly"] == 1
]

anomaly_data = X_test.iloc[anomaly_ids]

# Group similar incidents
scaler = StandardScaler()
scaled_data = scaler.fit_transform(anomaly_data)

number_of_groups = min(3, len(anomaly_data))

model = KMeans(
    n_clusters=number_of_groups,
    random_state=42,
    n_init=10
)

groups = model.fit_predict(scaled_data)

# Create incident fingerprints
fingerprints = []

for group_id in range(number_of_groups):

    group_records = anomaly_data.iloc[
        [i for i, label in enumerate(groups) if label == group_id]
    ]

    fingerprints.append({
        "fingerprint_id": int(group_id + 1),
        "incident_type": f"Abnormal Pattern {group_id + 1}",
        "incident_count": int(len(group_records)),
        "average_metrics": {
            str(column): round(float(value), 4)
            for column, value in group_records.mean().items()
        }
    })

# Save fingerprints
os.makedirs("backend", exist_ok=True)

with open("backend/incident_fingerprints.json", "w") as file:
    json.dump(fingerprints, file, indent=4)

print("FAULTLENS AI - INCIDENT FINGERPRINTING")
print("--------------------------------------")
print("Anomalies analysed:", len(anomaly_data))
print("Incident groups:", number_of_groups)
print("Fingerprints saved successfully!")
print("Output: backend/incident_fingerprints.json")
