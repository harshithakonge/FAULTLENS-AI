
import pandas as pd
from sklearn.ensemble import IsolationForest

# Load dataset
df = pd.read_csv("data/sample/performance_data.csv")

# Select performance metrics
features = ["cpu", "memory", "response_time", "error_rate"]
X = df[features]

# Create ML model
model = IsolationForest(
    contamination=0.25,
    random_state=42
)

# Detect anomalies
df["prediction"] = model.fit_predict(X)

# Display results
for index, row in df.iterrows():
    print(f"\nRecord {index + 1}")

    if row["prediction"] == -1:
        print("Status: Anomaly Detected")
    else:
        print("Status: Normal Behaviour")

print("\nAnomaly detection completed!")
