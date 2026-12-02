import csv
import os
import sqlite3
import json
from collections import Counter

from cpu_simulator import simulate_cpu_failure
from memory_simulator import simulate_memory_failure
from api_simulator import simulate_api_failure
from db import save_simulation
from dependency_graph import simulate_dependency_failure

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "sample", "performance_data.csv")

def analyze_saved_dependencies():

    db_path = os.path.join(BASE_DIR, "backend", "faultlens.db")
    connection = sqlite3.connect(db_path)

    rows = connection.execute("""
        SELECT id, component, result_data
        FROM simulation_history
        WHERE component IN ('CPU', 'Memory', 'API')
        ORDER BY id
    """).fetchall()

    existing = connection.execute("""
        SELECT input_data
        FROM simulation_history
        WHERE component = 'Dependency Graph'
    """).fetchall()

    processed_ids = set()

    for row in existing:
        try:
            saved_input = json.loads(row[0])
            if "source_simulation_id" in saved_input:
                processed_ids.add(saved_input["source_simulation_id"])
        except (json.JSONDecodeError, TypeError):
            continue

    connection.close()

    analyzed = []

    for simulation_id, component, result_json in rows:

        if simulation_id in processed_ids:
            continue

        result = json.loads(result_json)
        status = result.get("status", "").lower()

        if status not in ("critical", "warning"):
            continue

        dependency_result = simulate_dependency_failure(component)

        save_simulation(
            "Dependency Graph",
            {
                "source_simulation_id": simulation_id,
                "failed_component": component
            },
            dependency_result
        )

        analyzed.append(dependency_result)

    return {
        "analyzed_failures": len(analyzed),
        "dependency_results": analyzed
    }

def run_csv_simulations():
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"CSV file not found: {CSV_PATH}")

    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
        lines = [line for line in file if line.strip()]

    if not lines:
        raise ValueError("The CSV file is empty.")

    reader = csv.DictReader(lines, skipinitialspace=True)

    required_columns = {"cpu", "memory", "response_time", "error_rate"}
    actual_columns = {
        column.strip().lower() for column in (reader.fieldnames or [])
    }

    if not required_columns.issubset(actual_columns):
        raise ValueError("CSV must contain cpu, memory, response_time and error_rate columns.")

    status_counts = Counter()
    component_counts = Counter()
    failure_samples = []
    rows_processed = 0
    simulations_saved = 0

    for row_number, row in enumerate(reader, start=2):
        row = {
            key.strip().lower(): value
            for key, value in row.items()
            if key is not None
        }

        try:
            cpu = float(row["cpu"])
            memory = float(row["memory"])
            response_time = float(row["response_time"])
            error_rate = float(row["error_rate"])
        except (ValueError, TypeError, KeyError):
            raise ValueError(f"Invalid metric value in CSV row {row_number}.")

        simulations = [
            (
                "CPU",
                {"cpu_usage": cpu},
                simulate_cpu_failure(cpu)
            ),
            (
                "Memory",
                {"memory_usage": memory},
                simulate_memory_failure(memory)
            ),
            (
                "API",
                {
                    "response_time": response_time,
                    "error_rate": error_rate
                },
                simulate_api_failure(response_time, error_rate)
            )
        ]

        for component, input_data, result_data in simulations:
            save_simulation(component, input_data, result_data)

            status = result_data.get("status", "Unknown")
            status_counts[status] += 1
            component_counts[component] += 1
            simulations_saved += 1

            if status.lower() not in ("normal", "healthy", "success"):
                if len(failure_samples) < 10:
                    failure_samples.append({
                        "csv_row": row_number,
                        "component": component,
                        "input": input_data,
                        "result": result_data
                    })

        rows_processed += 1

    return {
        "message": "CSV metrics processed successfully.",
        "rows_processed": rows_processed,
        "simulations_saved": simulations_saved,
        "component_counts": dict(component_counts),
        "status_counts": dict(status_counts),
        "failure_samples": failure_samples
    }
