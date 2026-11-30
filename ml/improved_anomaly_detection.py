import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import precision_score, recall_score, f1_score

# Load training data
train_data = pd.read_csv(
    "data/ServerMachineDataset/train/machine-1-1.txt",
    header=None
)

# Load testing data
test_data = pd.read_csv(
    "data/ServerMachineDataset/test/machine-1-1.txt",
    header=None
)

# Load actual anomaly labels
labels = pd.read_csv(
    "data/ServerMachineDataset/test_label/machine-1-1.txt",
    header=None
)

actual = labels.iloc[:, 0].astype(int)

# Try different contamination settings
settings = [0.01, 0.02, 0.03, 0.05]

print("FAULTLENS AI - MODEL IMPROVEMENT")
print("--------------------------------")

for value in settings:

    model = IsolationForest(
        contamination=value,
        random_state=42
    )

    model.fit(train_data)

    predictions = model.predict(test_data)
    predictions = (predictions == -1).astype(int)

    precision = precision_score(actual, predictions, zero_division=0)
    recall = recall_score(actual, predictions, zero_division=0)
    f1 = f1_score(actual, predictions, zero_division=0)

    print(f"\nContamination: {value}")
    print(f"Precision: {precision:.2f}")
    print(f"Recall: {recall:.2f}")
    print(f"F1-score: {f1:.2f}")

print("\nComparison completed!")