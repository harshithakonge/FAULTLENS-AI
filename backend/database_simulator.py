
def simulate_database_failure(connection_available, query_time):

    if not isinstance(connection_available, bool) or query_time < 0:
        return {
            "error": "Invalid database metrics"
        }

    if connection_available == False or query_time >= 2000:
        status = "Critical"
        message = "Database failure detected. Check database connection or query performance."

    elif query_time >= 1000:
        status = "Warning"
        message = "Database queries are slow. Monitor database performance."

    else:
        status = "Normal"
        message = "Database is working normally."

    return {
        "connection_available": connection_available,
        "query_time_ms": query_time,
        "status": status,
        "message": message
    }
