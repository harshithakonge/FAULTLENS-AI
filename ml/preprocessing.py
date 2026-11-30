import pandas as pd

# Load training data
train_path = "data/ServerMachineDataset/train/machine-1-1.txt"
train_data = pd.read_csv(train_path, header=None)

# Load testing data
test_path = "data/ServerMachineDataset/test/machine-1-1.txt"
test_data = pd.read_csv(test_path, header=None)

print("FAULTLENS AI - DATA PREPROCESSING")

print("\nTraining Data:")
print("Rows:", train_data.shape[0])
print("Metrics:", train_data.shape[1])

print("\nTesting Data:")
print("Rows:", test_data.shape[0])
print("Metrics:", test_data.shape[1])

print("\nBoth datasets loaded successfully!")