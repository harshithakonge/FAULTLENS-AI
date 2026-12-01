# FaultLens AI — Frontend

Dark, responsive HTML/CSS/JavaScript dashboard with a fixed sidebar. Built against the Flask API routes found in the supplied repository.

## Included pages
- System overview
- Failure prediction
- Incident fingerprints
- Root cause analysis
- What-if simulator (clearly labelled client-side preview; not ML inference)
- Data & integration

## Run in VS Code

### 1. Extract/copy
Copy the `frontend` folder into the root of your existing `FAULTLENS-AI` repository. The structure should be:
```
FAULTLENS-AI/
  backend/
  ml/
  data/
  frontend/
```

### 2. Start the backend
Open a VS Code terminal at the repository root:
```bash
python -m pip install -r requirements.txt
python backend/app.py
```
The Flask API should be available at `http://127.0.0.1:5000`.

### 3. Start the frontend
Recommended: install the **Live Server** extension in VS Code.
- Right-click `frontend/index.html`
- Choose **Open with Live Server**

Alternatively, from the repository root:
```bash
python -m http.server 5500 --directory frontend
```
Then open `http://127.0.0.1:5500`.

### 4. Configure API URL
Open `frontend/js/api.js` and edit:
```js
const API_BASE = "http://127.0.0.1:5000";
```
Use the correct backend host/port if it differs.

## CORS
If the frontend runs on port 5500 and Flask on port 5000, the browser treats them as different origins. Install Flask-CORS and enable it in `backend/app.py`:
```bash
pip install flask-cors
```
Then add:
```python
from flask_cors import CORS
CORS(app)
```
Coordinate this small backend change with your backend teammate.

## Current API contract
The frontend uses the routes already present in `backend/app.py`:
- `GET /`
- `GET /api/summary`
- `GET /api/predictions`
- `GET /api/fingerprints`
- `GET /api/root-cause`
- `GET /api/tfp-rr` (available for later expansion)
- `GET /api/propagation`

The simulator is intentionally a local, illustrative rule-based preview because the current backend has no simulation endpoint. Do not present its score as an ML prediction. For real What-If functionality, the backend/ML team must define a request/response contract and implement an inference endpoint.

## Notes
- Chart.js and Google Fonts load from CDNs, so internet access is needed for those assets.
- If the API is offline, the UI displays empty states and a connection warning; it does not fabricate model results.
- The prediction table renders up to 250 filtered rows at a time for browser performance.
