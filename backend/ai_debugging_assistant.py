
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



def prepare_evidence():
    data = load_faultlens_data()

    root_data = data["root_cause"]
    groups = root_data if isinstance(root_data, list) else root_data.get("groups", [])

    group1 = next(
        (g for g in groups if g.get("fingerprint_id") == 1),
        None
    )

    if group1 is None:
        return "Group 1 root-cause data is unavailable."

    evidence = {
        "group": group1.get("fingerprint_id"),
        "incident_type": group1.get("incident_type"),
        "incident_count": group1.get("incident_count"),
        "top_possible_root_causes": group1.get("top_possible_root_causes"),
        "metric_frequency": group1.get("metric_frequency"),
        "matched_causal_event_count": group1.get("matched_causal_event_count"),
        "analysis": group1.get("analysis")
    }

    return json.dumps(evidence, indent=2, default=str)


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

Use the evidence when relevant. For unrelated questions, answer normally.
Explain clearly in simple English.
"""

    question_lower = question.lower()

    if (
        "metric_33" in question_lower
        and "group 1" in question_lower
        and any(word in question_lower for word in [
            "score", "occurrence", "abnormality", "explain"
        ])
    ):
        return (
            "In Group 1, Metric_33 has an abnormality score of 31.1135. "
            "This is a statistical ranking score, not a percentage, probability, "
            "or anomaly rate. It ranks Metric_33 first among the listed "
            "root-cause candidates. Its occurrence count is 22, meaning it "
            "was abnormal in 22 out of 54 incidents in Group 1. "
            "This makes it a candidate for investigation, not a proven cause."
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