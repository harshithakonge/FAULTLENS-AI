
def simulate_cpu_failure(cpu_usage):

    if cpu_usage < 0 or cpu_usage > 100:
        return {
            "error": "CPU usage must be between 0 and 100"
        }

    if cpu_usage >= 90:
        status = "Critical"
        message = "High CPU usage! Server failure risk is high."

    elif cpu_usage >= 70:
        status = "Warning"
        message = "CPU usage is increasing. Monitor the server."

    else:
        status = "Normal"
        message = "CPU usage is normal."

    return {
        "cpu_usage": cpu_usage,
        "status": status,
        "message": message
    }
