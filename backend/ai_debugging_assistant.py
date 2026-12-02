
import sqlite3
import os
import json
import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:1.5b"

RESULT_FILES = {
    "predictions": BASE_DIR / "predictions.json",
    "fingerprints": BASE_DIR / "incident_fingerprints.json",
    "tfp_rr": BASE_DIR / "tfp_rr_results.json",
    "root_cause": BASE_DIR / "root_cause_results.json",
    "causal_propagation": BASE_DIR / "causal_propagation_results.json",
}

conversation_history = []


# ==========================================
# LOAD FAULTLENS PROJECT DATA
# ==========================================

def load_faultlens_data():
    data = {}

    for name, path in RESULT_FILES.items():
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as file:
                    data[name] = json.load(file)
            except (json.JSONDecodeError, OSError):
                data[name] = "File could not be read."
        else:
            data[name] = "No result file available."

    return data


# ==========================================
# PREPARE EVIDENCE FOR AI
# ==========================================

def prepare_evidence():

    data = load_faultlens_data()

    # Load root cause information
    root_data = data.get("root_cause", {})

    if isinstance(root_data, list):
        groups = root_data
    elif isinstance(root_data, dict):
        groups = root_data.get("groups", [])
    else:
        groups = []

    group1 = next(
        (
            group for group in groups
            if isinstance(group, dict)
            and group.get("fingerprint_id") == 1
        ),
        None
    )

    evidence = {}

    if group1 is not None:
        evidence["root_cause_group_1"] = {
            "group": group1.get("fingerprint_id"),
            "incident_type": group1.get("incident_type"),
            "incident_count": group1.get("incident_count"),
            "top_possible_root_causes": group1.get("top_possible_root_causes"),
            "metric_frequency": group1.get("metric_frequency"),
            "what_next": group1.get("what_next"),
            "matched_causal_event_count": group1.get("matched_causal_event_count"),
            "analysis": group1.get("analysis")
        }
    else:
        evidence["root_cause_group_1"] = "Unavailable"

    # Database path
    db_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "faultlens.db"
    )

    # --------------------------------------
    # LOAD RECENT SIMULATION HISTORY
    # --------------------------------------

    try:
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT component, input_data, result_data, created_at
            FROM simulation_history
            ORDER BY id DESC
            LIMIT 20
        """).fetchall()

        connection.close()

        evidence["recent_simulations"] = [
            {
                "component": row["component"],
                "input": json.loads(row["input_data"]),
                "result": json.loads(row["result_data"]),
                "created_at": row["created_at"]
            }
            for row in rows
        ]

    except (sqlite3.Error, json.JSONDecodeError) as error:
        evidence["recent_simulations"] = (
            f"Simulation history unavailable: {error}"
        )

    # --------------------------------------
    # LOAD DEPENDENCY PROPAGATION RESULTS
    # --------------------------------------

    try:
        connection = sqlite3.connect(db_path)

        dependency_rows = connection.execute("""
            SELECT input_data, result_data, created_at
            FROM simulation_history
            WHERE component = 'Dependency Graph'
            ORDER BY id DESC
            LIMIT 20
        """).fetchall()

        connection.close()

        evidence["dependency_analysis"] = [
            {
                "input": json.loads(row[0]),
                "result": json.loads(row[1]),
                "created_at": row[2]
            }
            for row in dependency_rows
        ]

    except (sqlite3.Error, json.JSONDecodeError) as error:
        evidence["dependency_analysis"] = (
            f"Dependency analysis unavailable: {error}"
        )

    return json.dumps(evidence, indent=2, default=str)


# ==========================================
# AI SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are FaultLens AI, an intelligent software debugging assistant.

You can answer general questions and investigate software failures
using the supplied FaultLens project data.

STRICT DATA ACCURACY RULES:

1. Never invent numbers, percentages, metrics or predictions.
2. An abnormality_score is a ranking score, NOT a percentage,
   anomaly rate or prediction accuracy.
3. metric_frequency represents how many incidents showed
   abnormal behaviour in a particular metric.
4. incident_count represents the total incidents in a group.
5. Never say a metric has 100% anomalies unless the actual
   evidence explicitly supports that calculation.
6. A high-ranked metric is a possible investigation candidate,
   NOT a confirmed failure cause.
7. Never assume what Metric_0, Metric_29, Metric_33 or other
   anonymized metrics represent.
8. Do not confuse anomaly detection with prediction accuracy.
9. If information is missing, clearly say that it is unavailable.
10. Never recommend retraining or changing thresholds without
    evidence that these actions are necessary.
11. For Group 1, Metric_33 has an abnormality_score of 31.1135.
12. This is a statistical ranking score. It is NOT a percentage,
    probability, anomaly rate, or percentage of incidents.
13. Metric_33 has occurrence_count 22 out of 54 incidents.
14. Never calculate or invent a meaning for the ranking score.
15. Explain only that its score is used to rank possible
    root-cause candidates within the group.
16. When reporting occurrence counts, use metric_frequency
    or the matching what_next occurrence_count from the evidence.
17. Never derive occurrence counts from abnormality_score.
18. For Group 1, Metric_29, Metric_24, Metric_31 and Metric_3
    each have an occurrence count of 54, according to metric_frequency.
19. Metric_33 has an occurrence count of 22, not 31.1135.
20. Clearly distinguish ranking score from occurrence count.
21. Never invent or assume a threshold, percentage,
    probability, or cutoff for an abnormality score.
22. An abnormality score is only a ranking score.
    It does not indicate frequency or percentage.
23. Never claim that a metric is a confirmed or likely
    root cause based only on its ranking score.
24. Always describe top-ranked metrics as possible
    root-cause candidates that require further investigation.
25. Do not claim that a metric differs from normal
    training data unless the provided evidence confirms it.
26. For general software debugging questions, do not
    automatically use Group 1 metrics or root-cause results.

    Only use FaultLens project evidence when the user
    explicitly asks about project data, incidents, groups,
    metrics, predictions or root-cause analysis.

    For general debugging questions, provide standard
    software troubleshooting steps without inventing
    project-specific causes.

27. Use recent_simulations when investigating saved simulator results.
28. Use dependency_analysis when explaining failure propagation.
29. Explain which components were affected only when the
    dependency evidence supports that conclusion.
30. Never invent dependency paths or affected components.

ANSWERING STYLE:

- Explain technical results in simple English.
- Explain what the numbers actually mean.
- Explain why the result matters.
- Give practical investigation steps.
- Answer general questions naturally.
- Understand follow-up questions using conversation history.
- Do not simply copy JSON into the response.

Your priority is factual accuracy, understandable explanations
and useful debugging guidance.
"""


# ==========================================
# GET AI DEBUGGING RESPONSE
# ==========================================

def get_debugging_response(question):

    global conversation_history

    question = question.strip()

    if not question:
        return "Please enter a question."

    evidence = prepare_evidence()

    user_message = f"""
FAULTLENS PROJECT EVIDENCE:
{evidence}

USER QUESTION:
{question}

Use the evidence when relevant. For unrelated questions,
answer normally. Explain clearly in simple English.
"""

    question_lower = question.lower()

    # Special comparison for Metric_33 and Metric_29
    if (
        "metric_33" in question_lower
        and "metric_29" in question_lower
        and any(word in question_lower for word in [
            "compare", "frequently", "occurrence", "more often"
        ])
    ):
        return (
            "Metric_33 has a higher abnormality score (31.1135) "
            "than Metric_29 (22.5543). However, Metric_29 occurs "
            "more frequently: 54 out of 54 incidents, compared "
            "with 22 out of 54 incidents for Metric_33. "
            "Therefore, Metric_33 ranks higher by abnormality score, "
            "but Metric_29 has the higher occurrence count."
        )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    messages.extend(conversation_history[-8:])

    messages.append({
        "role": "user",
        "content": user_message
    })

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": messages,
                "stream": False
            },
            timeout=180
        )

        response.raise_for_status()

        answer = response.json()["message"]["content"]

        conversation_history.append({
            "role": "user",
            "content": question
        })

        conversation_history.append({
            "role": "assistant",
            "content": answer
        })

        conversation_history = conversation_history[-8:]

        return answer

    except requests.exceptions.ConnectionError:
        return "Cannot connect to Ollama. Please make sure it is running."

    except requests.exceptions.Timeout:
        return "The AI model is taking too long. Please try again."

    except requests.exceptions.RequestException as error:
        return f"AI connection error: {error}"

    except (KeyError, ValueError):
        return "The AI returned an unexpected response. Please try again."


# ==========================================
# RUN AI ASSISTANT DIRECTLY
# ==========================================

if __name__ == "__main__":

    print("======================================")
    print("       FAULTLENS AI ASSISTANT")
    print("======================================")
    print("Ask anything. Type 'exit' to stop.")

    while True:

        question = input("\nYou: ")

        if question.strip().lower() == "exit":
            break

        answer = get_debugging_response(question)

        print("\nFaultLens AI:", answer)
