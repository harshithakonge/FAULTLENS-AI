
from flask import Flask, jsonify
import json
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_json(filename):
    path = os.path.join(BASE_DIR, filename)

    if not os.path.exists(path):
        return None

    with open(path, "r") as file:
        return json.load(file)


@app.route("/")
def home():
    return jsonify({
        "message": "FAULTLENS AI Backend is running",
        "status": "success"
    })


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


if __name__ == "__main__":
    app.run(debug=True)
