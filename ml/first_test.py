
# FAULTLENS AI
# First Performance Monitoring Program

sample_metrics = [
    {"cpu": 35, "memory": 50, "response_time": 180},
    {"cpu": 95, "memory": 92, "response_time": 1800},
    {"cpu": 45, "memory": 60, "response_time": 250}
]

for index, record in enumerate(sample_metrics, start=1):

    print("\nRecord:", index)

    if record["cpu"] > 85:
        print("Warning: High CPU usage")

    if record["memory"] > 85:
        print("Warning: High memory usage")

    if record["response_time"] > 1000:
        print("Warning: High response time")

    print("Analysis completed.")
