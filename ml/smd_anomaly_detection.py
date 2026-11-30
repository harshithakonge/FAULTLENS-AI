import pandas as pd
from sklearn.ensemble import IsolationForest

# Load training and testing data
train_data = pd.read_csv(
    "data/ServerMachineDataset/train/machine-1-1.txt",
    header=None
)

test_data = pd.read_csv(
    "data/ServerMachineDataset/test/machine-1-1.txt",
    header=None
)

# Create the anomaly detection model
model = IsolationForest(
    contamination=0.05,
    random_state=42
)

# Learn normal patterns from training data
model.fit(train_data)

# Detect unusual patterns in testing data
predictions = model.predict(test_data)

# Count results
anomalies = sum(predictions == -1)
normal = sum(predictions == 1)

print("FAULTLENS AI - ANOMALY DETECTION")
print("--------------------------------")
print("Total test records:", len(test_data))
print("Normal records:", normal)
print("Anomalies detected:", anomalies)

print("\nAnomaly detection completed!")