# FaultLens AI — synopsis-aligned frontend

This frontend follows the technologies in your approved FaultLens AI synopsis:
- Frontend: HTML, CSS, JavaScript
- Backend connection: your existing Python Flask API
- Charts: Chart.js

It does **not** require React, Vite, Node.js, npm, Tailwind, or a frontend build step.

## 1. Place the folder

Extract this ZIP into your main project directory and rename the extracted folder to `frontend`:

```text
FAULTLENS-AI-main/
├── backend/
├── data/
├── ml/
└── frontend/
    ├── index.html
    ├── styles.css
    ├── app.js
    └── README.md
```

## 2. Add two small frontend-serving routes to Flask

Your current Flask app's `/` route returns JSON. To open the frontend through the same Flask server (and avoid browser CORS restrictions), make this small change in `backend/app.py`.

First, update the import at the top:

```python
from flask import Flask, jsonify, request, send_from_directory
```

After `BASE_DIR = ...`, add:

```python
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))

@app.route("/ui")
@app.route("/ui/")
def frontend_home():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/ui/<path:filename>")
def frontend_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)
```

Keep your existing API routes unchanged.

## 3. Run

From the main project directory (the folder containing `backend`):

```powershell
python backend/app.py
```

Keep that terminal open. Then open this address in Chrome:

```text
http://127.0.0.1:5000/ui
```

## API integration included

- `GET /`
- `GET /api/summary`
- `GET /api/predictions`
- `GET /api/fingerprints`
- `GET /api/root-cause`
- `GET /api/propagation`
- `POST /api/simulate/cpu`
- `POST /api/simulate/memory`
- `POST /api/simulate/api`
- `POST /api/simulate/database`
- `POST /api/dependency-graph`
- `POST /api/ai-debug`
- `GET /api/simulation-history`
- `GET /api/invisible-problem-detector`
- `GET /api/debugging-decision-navigator`

## Important integration boundaries

The supplied Flask backend does not currently expose dedicated endpoints for live CPU/memory telemetry, service topology, log upload/parsing, or crash uploads. Those screens therefore identify sample/illustrative views or clearly state that the API connection is not implemented. The service-map and causal graph visuals are schematic, not live dependency truth. Do not present them as real monitored topology until a backend endpoint supplies that data.

The What-If Simulator submits requests to the existing Flask endpoints and displays their actual JSON responses. The AI assistant depends on the backend's configured local AI service; it is optional.

Chart.js is loaded from jsDelivr CDN, so an internet connection is required for charts. The rest of the UI is plain HTML/CSS/JavaScript.
