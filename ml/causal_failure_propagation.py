
import pandas as pd
import json
import os

# Load test data
data = pd.read_csv(
    "data/ServerMachineDataset/test/machine-1-1.txt",
    header=None
)

# Load anomaly predictions
with open("backend/predictions.json", "r") as file:
    predictions = json.load(file)

# Load TFP-RR results
with open("backend/tfp_rr_results.json", "r") as file:
    tfp_results = json.load(file)

# Get predicted anomaly record IDs
anomaly_ids = {
    item["record_id"]
    for item in predictions
    if item["predicted_anomaly"] == 1
}

# Track consecutive abnormal records
propagation_events = []
previous_record = None

for record_id in sorted(anomaly_ids):
    if previous_record is None or record_id != previous_record + 1:
        propagation_events.append({
            "start_record": record_id,
            "end_record": record_id,
            "records_involved": 1
        })
    else:
        propagation_events[-1]["end_record"] = record_id
        propagation_events[-1]["records_involved"] += 1

    previous_record = record_id

# Summarise propagation
results = {
    "total_anomaly_records": len(anomaly_ids),
    "propagation_events": len(propagation_events),
    "events": propagation_events,
    "top_ranked_metrics": tfp_results["root_cause_ranking"][:5]
}

# Save results
os.makedirs("backend", exist_ok=True)

with open("backend/causal_propagation_results.json", "w") as file:
    json.dump(results, file, indent=4)

print("FAULTLENS AI - CAUSAL FAILURE PROPAGATION")
print("-----------------------------------------")
print("Anomaly records analysed:", len(anomaly_ids))
print("Propagation events identified:", len(propagation_events))
print("Results saved successfully!")
print("Output: backend/causal_propagation_results.json")

