
def simulate_api_failure(response_time, error_rate):

    if response_time < 0 or error_rate < 0 or error_rate > 100:
        return {
            "error": "Invalid API metrics"
        }

    if response_time >= 2000 or error_rate >= 20:
        status = "Critical"
        message = "API is experiencing severe performance problems."

    elif response_time >= 1000 or error_rate >= 5:
        status = "Warning"
        message = "API performance is degrading. Monitor it."

    else:
        status = "Normal"
        message = "API is working normally."

    return {
        "response_time_ms": response_time,
        "error_rate": error_rate,
        "status": status,
        "message": message
    }
