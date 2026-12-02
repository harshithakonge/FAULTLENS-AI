# FaultLens AI – Division 3 API Documentation

Base URL: http://127.0.0.1:5000

## Simulation APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/simulate/cpu | Simulate CPU failure |
| POST | /api/simulate/memory | Simulate memory failure |
| POST | /api/simulate/api | Simulate API failure |
| POST | /api/simulate/database | Simulate database failure |
| POST | /api/dependency-graph | Analyze dependency failure |
| POST | /api/ai-debug | Generate AI debugging guidance |

## Data and History APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/simulation-history | Retrieve simulation history |
| GET | /api/simulation-summary | Retrieve simulation statistics |
| POST | /api/simulate/csv | Process performance CSV data |
| POST | /api/analyze-dependencies | Analyze saved simulation dependencies |

## Advanced Debugging APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/invisible-problem-detector | Detect historical performance problems and trends |
| GET | /api/debugging-decision-navigator | Return possible causes and recommended debugging actions |

## Example Requests

CPU:
POST /api/simulate/cpu
Content-Type: application/json

{"cpu_usage": 95}

Memory:
POST /api/simulate/memory
Content-Type: application/json

{"memory_usage": 95}

API:
POST /api/simulate/api
Content-Type: application/json

{"response_time": 5000, "error_rate": 25}

Database:
POST /api/simulate/database
Content-Type: application/json

{"connection_available": false, "query_time": 5000}

## Important Notes

- Simulation results are stored in the SQLite database.
- CSV simulation processes the performance dataset and saves simulation results. Avoid repeated runs unless duplicate history entries are intended.
- The Invisible Problem Detector analyzes historical CSV records.
- The Debugging Decision Navigator provides possible causes and recommended actions. These are suggestions, not confirmed root causes.
- The local development server runs at http://127.0.0.1:5000.
