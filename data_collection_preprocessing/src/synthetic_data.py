# FaultLens AI
# Synthetic Data Generation Module

import pandas as pd

def generate_synthetic_data():
    data = {
        "cpu": [30, 35, 95, 40],
        "memory": [40, 45, 95, 50],
        "response_time": [150, 180, 1800, 200],
        "error_rate": [1, 0, 15, 1]
    }

    df = pd.DataFrame(data)
    return df

if __name__ == "__main__":
    print(generate_synthetic_data())
