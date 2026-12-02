
def simulate_memory_failure(memory_usage):

    if memory_usage < 0 or memory_usage > 100:
        return {
            "error": "Memory usage must be between 0 and 100"
        }

    if memory_usage >= 90:
        status = "Critical"
        message = "Memory usage is very high! Server may run out of memory."

    elif memory_usage >= 75:
        status = "Warning"
        message = "Memory usage is increasing. Monitor memory closely."

    else:
        status = "Normal"
        message = "Memory usage is normal."

    return {
        "memory_usage": memory_usage,
        "status": status,
        "message": message
    }
