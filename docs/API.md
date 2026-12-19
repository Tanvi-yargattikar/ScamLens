# API reference

Start with `python -m uvicorn backend.app.main:app --reload`. OpenAPI docs are served at `http://localhost:8000/docs`.

| Route | Purpose |
|---|---|
| `GET /api/health` | API and trained-model status |
| `GET /api/version` | Application version |
| `POST /api/analyze` | Model-backed message analysis (`text`, `model`, `defense`) |
| `POST /api/lab` | Seeded perturbations and original/attacked/defended comparison |
| `GET /api/results/summary` | Latest training report and experiment history |
| `GET /api/results/split-inflation` | Current result summary; leakage experiment not yet run |
| `GET /api/results/robustness` | Current result summary; robustness batch results not yet run |
| `GET /api/results/defense` | Clean-control and attacked-recall aggregates from the robustness experiment |
| `GET /api/results/calibration` | Reliability bins, Brier score, and expected calibration error |
| `GET /api/results/efficiency` | Model size, CPU, and single-message latency measurements |

Requests are capped at 1,000 characters. The backend does not log request text or save it in SQLite. Until a model is trained, `/api/analyze` and `/api/lab` return HTTP 503 with setup instructions. `smart` is intentionally unavailable until a fair second model has been trained and evaluated.
