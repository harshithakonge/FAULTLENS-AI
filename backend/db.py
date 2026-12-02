
import sqlite3
import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "faultlens.db")


def create_database():

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS simulation_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            component TEXT NOT NULL,
            input_data TEXT NOT NULL,
            result_data TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

    print("FaultLens database created successfully!")


if __name__ == "__main__":
    create_database()


def save_simulation(component, input_data, result_data):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO simulation_history
        (component, input_data, result_data)
        VALUES (?, ?, ?)
    """, (
        component,
        json.dumps(input_data),
        json.dumps(result_data)
    ))

    connection.commit()
    connection.close()

    print("Simulation result saved successfully!")
