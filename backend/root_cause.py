
import json
import os

# Load all analysis results
with open("backend/incident_fingerprints.json", "r") as file:
    fingerprints = json.load(file)

with open("backend/tfp_rr_results.json", "r") as file:
    tfp_results = json.load(file)

with open("backend/causal_propagation_results.json", "r") as file:
    propagation_results = json.load(file)

# Get top-ranked possible root causes
ranked_metrics = tfp_results["root_cause_ranking"]

# Get propagation information
propagation_events = propagation_results["events"]

# Prepare final root cause analysis
root_causes = []

for fingerprint in fingerprints:
    root_causes.append({
        "fingerprint_id": fingerprint["fingerprint_id"],
        "incident_type": fingerprint["incident_type"],
        "incident_count": fingerprint["incident_count"],
        "top_possible_root_causes": ranked_metrics[:5],
        "propagation_event_count": len(propagation_events),
        "analysis": "Ranked metric abnormalities and consecutive anomaly periods are provided for investigation.",
        "recommendation": "Inspect the highest-ranked metrics and review system logs around the identified anomaly periods."
    })

# Save final results
os.makedirs("backend", exist_ok=True)

with open("backend/root_cause_results.json", "w") as file:
    json.dump(root_causes, file, indent=4)

print("FAULTLENS AI - INTEGRATED ROOT CAUSE ANALYSIS")
print("---------------------------------------------")
print("Incident groups analysed:", len(root_causes))
print("Ranked metrics considered:", len(ranked_metrics))
print("Propagation events considered:", len(propagation_events))
print("Integrated results saved successfully!")
print("Output: backend/root_cause_results.json")
