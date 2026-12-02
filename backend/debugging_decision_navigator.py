from invisible_problem_detector import analyze_performance_trends


def build_debugging_decisions():

    detection = analyze_performance_trends()
    decisions = []

    recommendations = {
        "CPU": {
            "possible_causes": [
                "High processing workload",
                "Too many concurrent tasks",
                "Inefficient application processes"
            ],
            "recommended_actions": [
                "Check CPU-intensive processes",
                "Review application workload",
                "Optimize resource-intensive operations"
            ]
        },
        "Memory": {
            "possible_causes": [
                "Memory-intensive processes",
                "Possible memory leak",
                "Excessive application memory usage"
            ],
            "recommended_actions": [
                "Inspect memory-consuming processes",
                "Check for memory leaks",
                "Review memory allocation"
            ]
        },
        "API Response Time": {
            "possible_causes": [
                "Slow backend processing",
                "Network latency",
                "Slow database queries"
            ],
            "recommended_actions": [
                "Inspect API response logs",
                "Check backend processing time",
                "Review database query performance"
            ]
        },
        "API Error Rate": {
            "possible_causes": [
                "API request failures",
                "Backend service errors",
                "Dependency or connectivity problems"
            ],
            "recommended_actions": [
                "Inspect API error logs",
                "Check backend service health",
                "Verify dependent services"
            ]
        }
    }

    for finding in detection["findings"]:

        if finding["risk"] == "Normal":
            continue

        metric = finding["metric"]
        guidance = recommendations.get(metric, {})

        decisions.append({
            "metric": metric,
            "risk": finding["risk"],
            "current_value": finding["current_value"],
            "trend": finding["trend"],
            "problem_signal": finding["signal"],
            "possible_causes": guidance.get("possible_causes", []),
            "recommended_actions": guidance.get("recommended_actions", []),
            "next_action": (
                guidance.get("recommended_actions", ["Investigate the metric"])[0]
            ),
            "note": "Possible causes require investigation; they are not confirmed root causes."
        })

    if not decisions:
        decisions.append({
            "risk": "Normal",
            "message": "No warning or critical signals found in the analyzed performance data.",
            "next_action": "Continue monitoring performance metrics."
        })

    return {
        "navigator": "Debugging Decision Navigator",
        "overall_status": detection["overall_status"],
        "problem_count": len(detection["alerts"]),
        "decisions": decisions,
        "message": "Review each recommendation and investigate before applying changes."
    }
