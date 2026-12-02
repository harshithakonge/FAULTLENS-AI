import csv
import os

from cpu_simulator import simulate_cpu_failure
from memory_simulator import simulate_memory_failure
from api_simulator import simulate_api_failure

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "sample", "performance_data.csv")


def get_trend(values):
    if len(values) < 3:
        return "Insufficient data"

    recent = values[-3:]

    if recent[0] < recent[1] < recent[2]:
        return "Increasing"
    if recent[0] > recent[1] > recent[2]:
        return "Decreasing"
    if recent[0] == recent[1] == recent[2]:
        return "Stable"

    return "Fluctuating"


def analyze_performance_trends():

    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError("Performance CSV file not found.")

    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        headers = [
            str(name).strip().lower().lstrip("\ufeff")
            for name in (reader.fieldnames or [])
        ]

        required = {"cpu", "memory", "response_time", "error_rate"}

        if not required.issubset(set(headers)):
            raise ValueError(
                "Required CSV columns are missing. Found: " + str(headers)
            )

        rows = []

        for raw_row in reader:
            values = list(raw_row.values())
            row = {
                headers[index]: value
                for index, value in enumerate(values)
                if index < len(headers)
            }

            if not any(str(value or "").strip() for value in row.values()):
                continue

            try:
                rows.append({
                    "cpu": float(row["cpu"]),
                    "memory": float(row["memory"]),
                    "response_time": float(row["response_time"]),
                    "error_rate": float(row["error_rate"])
                })
            except (ValueError, TypeError, KeyError):
                raise ValueError("Invalid metric value in CSV data.")

    if not rows:
        raise ValueError("No performance records available.")

    metrics = {
        "CPU": [row["cpu"] for row in rows],
        "Memory": [row["memory"] for row in rows],
        "API Response Time": [row["response_time"] for row in rows],
        "API Error Rate": [row["error_rate"] for row in rows]
    }

    metric_statuses = {name: [] for name in metrics}

    for index, row in enumerate(rows, start=1):

        cpu_result = simulate_cpu_failure(row["cpu"])
        memory_result = simulate_memory_failure(row["memory"])
        api_result = simulate_api_failure(
            row["response_time"],
            row["error_rate"]
        )

        metric_statuses["CPU"].append(
            (index, cpu_result.get("status", "Unknown"))
        )
        metric_statuses["Memory"].append(
            (index, memory_result.get("status", "Unknown"))
        )
        metric_statuses["API Response Time"].append(
            (index, api_result.get("status", "Unknown"))
        )
        metric_statuses["API Error Rate"].append(
            (index, api_result.get("status", "Unknown"))
        )

    priority = {"normal": 0, "warning": 1, "critical": 2}
    findings = []
    alerts = []

    for metric, values in metrics.items():

        statuses = metric_statuses[metric]

        worst_record, worst_status = max(
            statuses,
            key=lambda item: priority.get(str(item[1]).lower(), 0)
        )

        worst_status_text = str(worst_status)
        worst_level = worst_status_text.lower()
        trend = get_trend(values)

        if worst_level == "critical":
            risk = "Critical"
            signal = "Critical performance condition detected in the CSV history."
        elif worst_level == "warning":
            risk = "Warning"
            signal = "Performance warning detected in the CSV history."
        elif trend == "Increasing":
            risk = "Warning"
            signal = "Early warning: the metric is increasing across the last three records."
        else:
            risk = "Normal"
            signal = "No warning or critical signal detected."

        finding = {
            "metric": metric,
            "current_value": values[-1],
            "maximum_value": max(values),
            "trend": trend,
            "worst_status": worst_status_text,
            "risk": risk,
            "worst_record_number": worst_record,
            "signal": signal
        }

        findings.append(finding)

        if risk != "Normal":
            alerts.append(finding)

    overall_status = "Normal"

    if any(item["risk"] == "Critical" for item in findings):
        overall_status = "Critical"
    elif alerts:
        overall_status = "Warning"

    return {
        "detector": "Invisible Problem Detector",
        "overall_status": overall_status,
        "records_analyzed": len(rows),
        "findings": findings,
        "alerts": alerts,
        "message": (
            "Potential problems detected. Investigate the alerts."
            if alerts else
            "No warning or critical signals detected."
        )
    }
