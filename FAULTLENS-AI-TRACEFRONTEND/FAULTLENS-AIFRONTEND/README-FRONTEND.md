# FaultLens AI — Trace Console Frontend

This is the complete frontend styled to closely follow the supplied DEBUG DISTRIBUTED reference:
- midnight navy / near-black canvas
- thin cyan instrumentation borders and restrained cyan glow
- Orbitron display typography, Rajdhani interface typography, IBM Plex Mono technical labels
- compact observability-console navigation and panels
- red/amber/green reserved for incident states

## Run
1. Keep the existing Flask backend running at `http://127.0.0.1:5000`.
2. Open this `frontend` folder in VS Code.
3. Start Live Server from `index.html`.
4. The frontend fetches the repository's existing Flask JSON endpoints.

## Important data note
The visual language is inspired by the supplied distributed-tracing reference. FaultLens pages use the actual API payloads available in this repository; no synthetic geographic map, trace waterfall, or fake monitoring stream is added. The What-if preview remains explicitly illustrative until a backend simulation endpoint is implemented.
