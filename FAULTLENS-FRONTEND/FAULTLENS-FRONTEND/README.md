# FAULTLENS AI — React Frontend

A dark, dense enterprise-style React/Vite frontend for the supplied FaultLens Flask backend. The homepage follows the agreed reference structure: left navigation, compact KPI strip, system topology overview, alert summary, recent incident groups, AI insights, predictive analytics, workflow and activity panels.

## Included screens

- Overview dashboard
- System Metrics and Application Performance
- System Service Map (interactive component selection + actual dependency simulation)
- Failure Prediction and Anomaly Detection
- Failure Risk Estimation
- Root Cause Analysis
- Causal Graph Explorer / TFP-RR evidence
- Incident Fingerprinting and similarity view
- Failure Propagation
- What-If Failure Simulator (CPU, memory, API, database, dependency)
- Invisible Problem Detector
- Debugging Decision Navigator
- Log Analyzer screen (upload UI prepared; actual upload disabled until backend endpoint exists)
- Crash & Error Analysis, Diagnostic Reports
- Incident History and Simulation History
- FaultLens AI Assistant (floating drawer and dedicated page)
- Settings / integration coverage

## Actual backend integration

The frontend calls the existing Flask routes:

- `GET /api/predictions`
- `GET /api/summary`
- `GET /api/fingerprints`
- `GET /api/tfp-rr`
- `GET /api/propagation`
- `GET /api/root-cause`
- `GET /api/simulation-history`
- `GET /api/simulation-summary`
- `GET /api/invisible-problem-detector`
- `GET /api/debugging-decision-navigator`
- `POST /api/simulate/cpu`
- `POST /api/simulate/memory`
- `POST /api/simulate/api`
- `POST /api/simulate/database`
- `POST /api/dependency-graph`
- `POST /api/ai-debug`
- `POST /api/simulate/csv` and `POST /api/analyze-dependencies` are supported in the existing What-If screen.

## Run locally (Windows / VS Code)

1. Extract this folder beside the existing `backend` folder, or use it as a separate frontend project.
2. Install Node.js 18 or newer.
3. Open a terminal in this frontend folder and run:

   ```powershell
   npm install
   npm run dev
   ```

4. In a second terminal, start Flask from the existing backend folder:

   ```powershell
   cd ..\FAULTLENS-AI-main\backend
   python app.py
   ```

5. Open the Vite URL printed in the terminal, normally `http://localhost:5173`.

Vite proxies `/api` calls to `http://127.0.0.1:5000`; CORS is therefore not required during local development.

## AI assistant setup

The frontend calls `POST /api/ai-debug`. The supplied backend calls Ollama at `http://localhost:11434/api/chat` using `qwen2.5:1.5b`. Run Ollama on the same machine as Flask and ensure the model is pulled/available. No API key was present in the supplied backend. The browser must not call Ollama directly or contain private credentials.

## Honest integration boundaries

The supplied backend does **not** expose live telemetry ingestion, real service discovery/health, a fully directed metric-to-metric causal graph, log upload/analysis, a persistent incident lifecycle API, or report export. Those screens are included with explanatory states; they do not fabricate live values or claim those capabilities are already connected. The Service Map uses only the dependency structure defined in `backend/dependency_graph.py`. The Causal Graph Explorer displays the temporal propagation and TFP-RR evidence actually returned by the backend, without inventing causal edges.

The KPI row uses available project data. MTTR, uptime, throughput and live health are not displayed as fabricated metrics.
