
import pandas as pd
import numpy as np
import json
import os

# Load training and testing data
train = pd.read_csv(
    "data/ServerMachineDataset/train/machine-1-1.txt",
    header=None
)

test = pd.read_csv(
    "data/ServerMachineDataset/test/machine-1-1.txt",
    header=None
)

# Load anomaly predictions
with open("backend/predictions.json", "r") as file:
    predictions = json.load(file)

# Calculate normal behaviour from training data
normal_mean = train.mean()
normal_std = train.std().replace(0, 1)

# Calculate abnormality score for each metric
scores = ((test - normal_mean).abs() / normal_std).mean()

# Rank metrics by abnormality
ranked_metrics = scores.sort_values(ascending=False)

# Identify predicted anomaly records
anomaly_records = [
    item["record_id"]
    for item in predictions
    if item["predicted_anomaly"] == 1
]

# Analyse temporal propagation
propagation = []

for record_id in anomaly_records:
    row_index = record_id - 1
    propagation.append({
        "record_id": record_id,
        "abnormal_metrics": [
            f"Metric_{i}"
            for i, value in enumerate(
                ((test.iloc[row_index] - normal_mean).abs() / normal_std)
            )
            if value > 3
        ]
    })

# Create ranked root cause candidates
root_cause_ranking = []

for rank, (metric, score) in enumerate(ranked_metrics.head(10).items(), start=1):
    root_cause_ranking.append({
        "rank": rank,
        "metric": f"Metric_{metric}",
        "abnormality_score": round(float(score), 4)
    })

# Save results
os.makedirs("backend", exist_ok=True)

results = {
    "total_anomaly_records": len(anomaly_records),
    "temporal_propagation": propagation,
    "root_cause_ranking": root_cause_ranking
}

with open("backend/tfp_rr_results.json", "w") as file:
    json.dump(results, file, indent=4)

print("FAULTLENS AI - TFP-RR")
print("---------------------")
print("Anomaly records analysed:", len(anomaly_records))
print("Metrics ranked:", len(root_cause_ranking))
print("Results saved successfully!")
print("Output: backend/tfp_rr_results.json")
