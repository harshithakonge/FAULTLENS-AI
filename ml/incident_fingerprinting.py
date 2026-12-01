import pandas as pd
import json
import os

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# 1. Load server data
data = pd.read_csv(
    "data/ServerMachineDataset/test/machine-1-1.txt",
    header=None
)

# 2. Load predictions
with open("backend/predictions.json", "r") as file:
    predictions = json.load(file)

# 3. Recreate the feature dataset used by the model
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

# 4. Recreate the same valid-row alignment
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

# 5. Match prediction IDs to feature rows
anomaly_positions = [
    int(item["record_id"]) - 1
    for item in predictions
    if item["predicted_anomaly"] == 1
]

if len(predictions) != len(X_test):
    raise ValueError(
        f"Prediction rows ({len(predictions)}) do not match "
        f"feature test rows ({len(X_test)})."
    )

if any(i < 0 or i >= len(X_test) for i in anomaly_positions):
    raise ValueError("Prediction record ID is outside the feature dataset.")

anomaly_data = X_test.iloc[anomaly_positions]

if len(anomaly_data) == 0:
    raise ValueError("No predicted anomalies found.")

# 6. Group similar incidents
scaler = StandardScaler()
scaled_data = scaler.fit_transform(anomaly_data)

number_of_groups = min(3, len(anomaly_data))

model = KMeans(
    n_clusters=number_of_groups,
    random_state=42,
    n_init=10
)

groups = model.fit_predict(scaled_data)

# 7. Save group membership and record mapping
fingerprints = []

for group_id in range(number_of_groups):

    positions = [
        i for i, label in enumerate(groups)
        if label == group_id
    ]

    group_records = anomaly_data.iloc[positions]

    prediction_record_ids = [
        anomaly_positions[i] + 1
        for i in positions
    ]

    original_data_rows = [
        int(X_test.index[anomaly_positions[i]])
        for i in positions
    ]

    fingerprints.append({
        "fingerprint_id": int(group_id + 1),
        "incident_type": f"Abnormal Pattern {group_id + 1}",
        "incident_count": int(len(group_records)),

        "record_ids": prediction_record_ids,

        "original_data_row_indices": original_data_rows,

        "average_metrics": {
            str(column): round(float(value), 4)
            for column, value in group_records.mean().items()
        }
    })

# 8. Save results
os.makedirs("backend", exist_ok=True)

with open("backend/incident_fingerprints.json", "w") as file:
    json.dump(fingerprints, file, indent=4)

print("FAULTLENS AI - INCIDENT FINGERPRINTING")
print("--------------------------------------")
print("Anomalies analysed:", len(anomaly_data))
print("Incident groups:", number_of_groups)

for item in fingerprints:
    print(
        f"Group {item['fingerprint_id']}: "
        f"{item['incident_count']} incidents"
    )

print("Record IDs mapped successfully!")
print("Output: backend/incident_fingerprints.json")