import json
import os
from collections import Counter

# 1. Load analysis results
with open("backend/incident_fingerprints.json", "r") as file:
    fingerprints = json.load(file)

with open("backend/tfp_rr_results.json", "r") as file:
    tfp_results = json.load(file)

with open("backend/causal_propagation_results.json", "r") as file:
    propagation_results = json.load(file)

# 2. Load group-wise rankings
group_rankings = {
    str(item["fingerprint_id"]): item
    for item in tfp_results.get("group_root_cause_ranking", [])
}

metric_events = tfp_results.get("temporal_propagation", [])
causal_events = propagation_results.get("events", [])

# 3. Generate recommendations
def get_recommendation(metric_name, score):

    return (
        f"Investigate {metric_name}. Its abnormality score is "
        f"{score}. Compare its behaviour with normal training "
        f"data and inspect related system logs."
    )


# 4. Analyse each incident group
root_causes = []

for fingerprint in fingerprints:

    group_id = fingerprint["fingerprint_id"]
    group_key = str(group_id)

    record_ids = set(fingerprint.get("record_ids", []))

    # Get this group's own ranking
    group_data = group_rankings.get(group_key, {})

    top_causes = group_data.get(
        "root_cause_candidates", []
    )[:5]

    # Get abnormal metrics belonging to this group
    group_metric_events = [
        event for event in metric_events
        if str(event.get("fingerprint_id")) == group_key
    ]

    # Count how frequently each metric appears
    metric_frequency = Counter()

    for event in group_metric_events:
        metric_frequency.update(
            event.get("abnormal_metrics", [])
        )

    # Generate group-specific explanations
    metric_names = [
        item["metric"] for item in top_causes
    ]

    if metric_names:
        explanation = (
            f"Incident group {group_id} contains "
            f"{len(record_ids)} predicted anomalies. "
            f"Its highest-ranked abnormal metric candidates are: "
            + ", ".join(metric_names)
            + ". These are investigation candidates, "
              "not confirmed causes."
        )
    else:
        explanation = (
            f"Incident group {group_id} has no available "
            "group-specific metric ranking."
        )

    # Generate recommendations
    recommendations = []

    for metric in top_causes:
        metric_name = metric["metric"]
        score = metric["abnormality_score"]

        recommendations.append({
            "metric": metric_name,
            "abnormality_score": score,
            "occurrence_count": metric_frequency.get(
                metric_name, 0
            ),
            "action": get_recommendation(
                metric_name, score
            )
        })

       # Match causal events using record ranges
    matched_causal_events = []

    for event in causal_events:

        start = event.get("start_record")
        end = event.get("end_record")

        if start is None or end is None:
            continue

        matched_records = [
            record_id for record_id in record_ids
            if start <= record_id <= end
        ]

        if matched_records:
            matched_causal_events.append({
                **event,
                "matched_record_count": len(matched_records)
            })

    # Add this group's final analysis
    root_causes.append({

        "fingerprint_id": group_id,
        "incident_type": fingerprint["incident_type"],
        "incident_count": fingerprint["incident_count"],
        "record_ids": sorted(record_ids),
        "top_possible_root_causes": top_causes,
        "metric_frequency": dict(metric_frequency),
        "why_detected": explanation,
        "matched_causal_event_count": len(matched_causal_events),
        "matched_causal_events": matched_causal_events,
        "what_next": recommendations,

        "analysis": (
            "Group-specific metric rankings and abnormal "
            "metric occurrences support root cause investigation. "
            "Ranked metrics are candidates, not proven causes."
        )
    })


# Save final results
os.makedirs("backend", exist_ok=True)

with open("backend/root_cause_results.json", "w") as file:
    json.dump(root_causes, file, indent=4)

print("FAULTLENS AI - GROUP-WISE ROOT CAUSE ANALYSIS")
print("---------------------------------------------")
print("Incident groups analysed:", len(root_causes))

for group in root_causes:
    print(
        f"\nGroup {group['fingerprint_id']}: "
        f"{group['incident_count']} incidents"
    )

    for cause in group["top_possible_root_causes"][:3]:
        print(
            f"  {cause['metric']} - "
            f"Score: {cause['abnormality_score']}"
        )

    print(
        "Matched causal events:",
        group["matched_causal_event_count"]
    )

print("\nAnalysis saved successfully!")
print("Output: backend/root_cause_results.json")