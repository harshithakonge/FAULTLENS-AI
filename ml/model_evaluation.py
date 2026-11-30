import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, confusion_matrix

# Load training and testing data
train_data = pd.read_csv(
    "data/ServerMachineDataset/train/machine-1-1.txt",
    header=None
)

test_data = pd.read_csv(
    "data/ServerMachineDataset/test/machine-1-1.txt",
    header=None
)

# Load actual anomaly labels
labels = pd.read_csv(
    "data/ServerMachineDataset/test_label/machine-1-1.txt",
    header=None
)

# Train the model
model = IsolationForest(
    contamination=0.05,
    random_state=42
)

model.fit(train_data)

# Predict anomalies
predictions = model.predict(test_data)

# Convert predictions: normal = 0, anomaly = 1
predictions = (predictions == -1).astype(int)

# Convert actual labels to 0 and 1
actual = labels.iloc[:, 0].astype(int)

# Display evaluation
print("FAULTLENS AI - MODEL EVALUATION")
print("--------------------------------")

print("\nConfusion Matrix:")
print(confusion_matrix(actual, predictions))

print("\nClassification Report:")
print(classification_report(actual, predictions))

print("\nEvaluation completed!")