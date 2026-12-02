
from flask import Flask, jsonify, request
import json
import os
import sqlite3
from db import save_simulation
from ai_debugging_assistant import get_debugging_response

from csv_simulation import run_csv_simulations
from cpu_simulator import simulate_cpu_failure
from memory_simulator import simulate_memory_failure
from api_simulator import simulate_api_failure
from database_simulator import simulate_database_failure
from dependency_graph import simulate_dependency_failure
from csv_simulation import analyze_saved_dependencies
from invisible_problem_detector import analyze_performance_trends
from debugging_decision_navigator import build_debugging_decisions

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_json(filename):
    path = os.path.join(BASE_DIR, filename)

    if not os.path.exists(path):
        return None

    with open(path, "r") as file:
        return json.load(file)


# ---------------- HOME ----------------

@app.route("/")
def home():
    return jsonify({
        "message": "FAULTLENS AI Backend is running",
        "status": "success"
    })


# ---------------- DIVISION 2: EXISTING APIs ----------------

@app.route("/api/predictions")
def get_predictions():
    data = load_json("predictions.json")
    if data is None:
        return jsonify({"error": "Predictions not found"}), 404
    return jsonify(data)


@app.route("/api/summary")
def get_summary():
    data = load_json("predictions.json")
    if data is None:
        return jsonify({"error": "Predictions not found"}), 404

    total = len(data)
    anomalies = sum(
        item["predicted_anomaly"] == 1 for item in data
    )

    return jsonify({
        "total_records": total,
        "normal_records": total - anomalies,
        "anomalies_detected": anomalies
    })


@app.route("/api/fingerprints")
def get_fingerprints():
    data = load_json("incident_fingerprints.json")
    if data is None:
        return jsonify({"error": "Fingerprints not found"}), 404
    return jsonify(data)


@app.route("/api/tfp-rr")
def get_tfp_rr():
    data = load_json("tfp_rr_results.json")
    if data is None:
        return jsonify({"error": "TFP-RR results not found"}), 404
    return jsonify(data)


@app.route("/api/propagation")
def get_propagation():
    data = load_json("causal_propagation_results.json")
    if data is None:
        return jsonify({"error": "Propagation results not found"}), 404
    return jsonify(data)


@app.route("/api/root-cause")
def get_root_cause():
    data = load_json("root_cause_results.json")
    if data is None:
        return jsonify({"error": "Root cause results not found"}), 404
    return jsonify(data)


@app.route("/api/root-cause/<int:fingerprint_id>")
def get_root_cause_by_id(fingerprint_id):
    data = load_json("root_cause_results.json")

    if data is None:
        return jsonify({"error": "Root cause results not found"}), 404

    for fingerprint in data:
        if fingerprint["fingerprint_id"] == fingerprint_id:
            return jsonify(fingerprint)

    return jsonify({"error": "Fingerprint not found"}), 404


# ---------------- DIVISION 3: SIMULATION APIs ----------------

@app.route("/api/simulate/cpu", methods=["POST"])
def simulate_cpu():
    data = request.get_json(silent=True) or {}

    if "cpu_usage" not in data:
        return jsonify({"error": "cpu_usage is required"}), 400

    result = simulate_cpu_failure(data["cpu_usage"])
    save_simulation("CPU", data, result)

    return jsonify(result)


@app.route("/api/simulate/memory", methods=["POST"])
def simulate_memory():
    data = request.get_json(silent=True) or {}

    if "memory_usage" not in data:
        return jsonify({"error": "memory_usage is required"}), 400

    result = simulate_memory_failure(data["memory_usage"])
    save_simulation("Memory", data, result)

    return jsonify(result)


@app.route("/api/simulate/api", methods=["POST"])
def simulate_api():
    data = request.get_json(silent=True) or {}

    if "response_time" not in data or "error_rate" not in data:
        return jsonify({
            "error": "response_time and error_rate are required"
        }), 400

    result = simulate_api_failure(
        data["response_time"],
        data["error_rate"]
    )

    save_simulation("API", data, result)

    return jsonify(result)


@app.route("/api/simulate/database", methods=["POST"])
def simulate_database():
    data = request.get_json(silent=True) or {}

    if "connection_available" not in data or "query_time" not in data:
        return jsonify({
            "error": "connection_available and query_time are required"
        }), 400

    result = simulate_database_failure(
        data["connection_available"],
        data["query_time"]
    )

    save_simulation("Database", data, result)

    return jsonify(result)


# ---------------- DEPENDENCY GRAPH ----------------

@app.route("/api/dependency-graph", methods=["POST"])
def dependency_graph():
    data = request.get_json(silent=True) or {}

    if "failed_component" not in data:
        return jsonify({"error": "failed_component is required"}), 400

    result = simulate_dependency_failure(data["failed_component"])

    save_simulation("Dependency Graph", data, result)

    return jsonify(result)

# ---------------- AI DEBUGGING ASSISTANT ----------------

@app.route("/api/ai-debug", methods=["POST"])
def ai_debug():
    data = request.get_json(silent=True) or {}

    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "question is required"}), 400

    answer = get_debugging_response(question)

    return jsonify({
        "answer": answer
    })
# ---------------- SIMULATION HISTORY ----------------

@app.route("/api/simulation-history")
def get_simulation_history():
    db_path = os.path.join(BASE_DIR, "faultlens.db")

    if not os.path.exists(db_path):
        return jsonify({"error": "Simulation database not found"}), 404

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM simulation_history
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    connection.close()

    history = []

    for row in rows:
        history.append({
            "id": row["id"],
            "component": row["component"],
            "input_data": json.loads(row["input_data"]),
            "result_data": json.loads(row["result_data"]),
            "created_at": row["created_at"]
        })

    return jsonify(history)


# ---------------- SIMULATION SUMMARY ----------------

@app.route("/api/simulation-summary")
def get_simulation_summary():
    db_path = os.path.join(BASE_DIR, "faultlens.db")

    if not os.path.exists(db_path):
        return jsonify({"error": "Simulation database not found"}), 404

    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT component, result_data
        FROM simulation_history
    """)

    rows = cursor.fetchall()
    connection.close()

    status_counts = {
        "Critical": 0,
        "Warning": 0,
        "Normal": 0
    }

    component_counts = {}

    for component, result_data in rows:
        result = json.loads(result_data)
        status = result.get("status")

        if status in status_counts:
            status_counts[status] += 1

        component_counts[component] = (
            component_counts.get(component, 0) + 1
        )

    return jsonify({
        "total_simulations": len(rows),
        "status_counts": status_counts,
        "component_counts": component_counts
    })

@app.route("/api/simulate/csv", methods=["POST"])
def simulate_csv():
    try:
        result = run_csv_simulations()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/analyze-dependencies", methods=["POST"])
def analyze_dependencies():
    try:
        result = analyze_saved_dependencies()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- INVISIBLE PROBLEM DETECTOR ----------------

@app.route("/api/invisible-problem-detector", methods=["GET"])
def invisible_problem_detector():
    try:
        return jsonify(analyze_performance_trends())
    except (ValueError, FileNotFoundError) as error:
        return jsonify({"error": str(error)}), 400
    except Exception as error:
        app.logger.exception("Invisible Problem Detector failed")
        return jsonify({"error": "Problem detection failed."}), 500


# ---------------- DEBUGGING DECISION NAVIGATOR ----------------

@app.route("/api/debugging-decision-navigator", methods=["GET"])
def debugging_decision_navigator():
    try:
        return jsonify(build_debugging_decisions())
    except (ValueError, FileNotFoundError) as error:
        return jsonify({"error": str(error)}), 400
    except Exception as error:
        app.logger.exception("Debugging Decision Navigator failed")
        return jsonify({"error": "Debugging decision generation failed."}), 500


# ---------------- RUN SERVER ----------------

if __name__ == "__main__":
    app.run(debug=True)
