import pandas as pd
import numpy as np
import json
import os

# 1. Load training and testing data
train = pd.read_csv(
    "data/ServerMachineDataset/train/machine-1-1.txt",
    header=None
)

test = pd.read_csv(
    "data/ServerMachineDataset/test/machine-1-1.txt",
    header=None
)

# 2. Load incident fingerprints
with open("backend/incident_fingerprints.json", "r") as file:
    fingerprints = json.load(file)

# 3. Learn normal metric behaviour
normal_mean = train.mean()
normal_std = train.std().replace(0, 1)

# Calculate standardised deviations for every test row
z_scores = (test - normal_mean).abs() / normal_std

# 4. Analyse each incident group separately
group_rankings = []
propagation = []

for fingerprint in fingerprints:

    fingerprint_id = fingerprint["fingerprint_id"]
    record_ids = fingerprint["record_ids"]
    raw_rows = fingerprint["original_data_row_indices"]

    if len(record_ids) != len(raw_rows):
        raise ValueError(
            f"Record mapping mismatch in group {fingerprint_id}"
        )

    group_scores = z_scores.iloc[raw_rows]

    # Rank metrics specifically for this group
    metric_scores = group_scores.mean().sort_values(
        ascending=False
    )

    ranked_metrics = []

    for rank, (metric, score) in enumerate(
        metric_scores.head(10).items(), start=1
    ):
        ranked_metrics.append({
            "rank": rank,
            "metric": f"Metric_{metric}",
            "abnormality_score": round(float(score), 4)
        })

    group_rankings.append({
        "fingerprint_id": fingerprint_id,
        "incident_type": fingerprint["incident_type"],
        "incident_count": len(record_ids),
        "root_cause_candidates": ranked_metrics
    })

    # Record-level abnormality analysis
    for record_id, raw_row in zip(record_ids, raw_rows):

        row_scores = z_scores.iloc[raw_row]

        abnormal_metrics = [
            f"Metric_{i}"
            for i, value in enumerate(row_scores)
            if value > 3
        ]

        propagation.append({
            "record_id": record_id,
            "fingerprint_id": fingerprint_id,
            "original_data_row_index": raw_row,
            "abnormal_metrics": abnormal_metrics
        })

# 5. Calculate overall metric ranking for reference
global_scores = z_scores.mean().sort_values(ascending=False)

root_cause_ranking = []

for rank, (metric, score) in enumerate(
    global_scores.head(10).items(), start=1
):
    root_cause_ranking.append({
        "rank": rank,
        "metric": f"Metric_{metric}",
        "abnormality_score": round(float(score), 4)
    })

# 6. Save results
results = {
    "total_anomaly_records": len(propagation),
    "temporal_propagation": propagation,
    "root_cause_ranking": root_cause_ranking,
    "group_root_cause_ranking": group_rankings
}

os.makedirs("backend", exist_ok=True)

with open("backend/tfp_rr_results.json", "w") as file:
    json.dump(results, file, indent=4)

print("FAULTLENS AI - GROUP-WISE TFP-RR")
print("--------------------------------")
print("Anomalies analysed:", len(propagation))

for group in group_rankings:
    print(
        f"Group {group['fingerprint_id']}: "
        f"{group['incident_count']} incidents"
    )
    print("Top metric:", group["root_cause_candidates"][0]["metric"])

print("Group-wise rankings generated!")
print("Output: backend/tfp_rr_results.json")