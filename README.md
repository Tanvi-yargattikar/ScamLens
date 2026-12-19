# ScamLens

**Explainable scam-SMS detection, stress-tested against disguise tricks.**

Paste a message and see a calibrated risk score, the words that drove it, link warnings, and whether common obfuscation attacks can fool the model.

![Check tab](docs/img/check.png)

| Stress test | Evidence |
|---|---|
| ![Stress test](docs/img/stress.png) | ![Evidence](docs/img/evidence.png) |

## Why this project
Most spam classifiers report one high accuracy number. ScamLens asks harder questions:
- **Why** was this message flagged? (word-level explanations)
- **Can a scammer fool it?** (8 obfuscation attacks plus a normalization defense)
- **Is the score honest?** (calibrated probabilities, leakage-aware evaluation)

## Results (dataset: 2,267 Indian SMS, seed 42)
| Experiment | Result |
|---|---|
| Random split, F1 | 0.996 (recall 0.991) |
| Template-grouped split, F1 | 0.987 (recall 0.975) |
| Recall under attack, baseline vs normalized | 0.983 vs 0.991 |
| Inference | ~1.2 ms median per message on CPU, 0.48 MB model |

These numbers are measured on the training dataset's distribution, where many messages share templates. They do **not** predict real-world accuracy. Real SMS outside this dataset can score differently, which is why the app labels every score as a model estimate.

## Features
- Character TF-IDF + logistic regression, Platt-calibrated
- Word-level explanations by occlusion (`/api/explain`)
- Offline link checks: look-alike brands, shorteners, IP hosts, non-HTTPS
- Stress test lab with 8 attacks and a defense (`/api/lab`)
- Template-aware split comparison with bootstrap confidence intervals
- Feedback reporting that never stores message text
- 18 automated tests and GitHub Actions CI

## Tech stack
React 19, Motion, Vite · FastAPI, Pydantic, SQLAlchemy · scikit-learn, pandas · pytest, Docker

## Quick start
Python 3.11 or 3.12. The first run downloads the public dataset from Kaggle and trains the model, so it needs internet.

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
# macOS / Linux
.venv/bin/pip install -r requirements.txt && .venv/bin/python run.py
```

Open http://localhost:8000. If the Kaggle download asks for authentication, download the dataset manually into `data/raw/spam_ham_india.csv`.

**Docker:** `docker compose up --build`

**UI development** (Node 22+): `cd frontend && npm ci && npm run dev`
**Tests:** `pip install -r requirements-dev.txt && pytest`

## API
| Endpoint | Purpose |
|---|---|
| `POST /api/analyze` | Risk score, verdict, signals |
| `POST /api/explain` | Word impact and link checks |
| `POST /api/lab` | Attack and defend a message |
| `POST /api/feedback` | Report a wrong result |
| `GET /api/results/{name}` | Experiment reports |

More detail is in `docs/`.

## Project structure
```
backend/   FastAPI app and services
ml/        training, evaluation, experiments
frontend/  React interface
tests/     pytest suite
docs/      methods, datasets, evaluation, API
```

## Limitations
- Trained on one public dataset, so scores are not real-world fraud guarantees.
- A hand-written rule lowers scores for routine debit/credit alerts with no link or request.
- The brand list for link checks is small.
- Feedback is saved to `artifacts/feedback.jsonl` but is not yet used to retrain.

## Dataset
[Indian Telecom SMS Spam Collection](https://www.kaggle.com/datasets/junioralive/india-spam-sms-classification) (MIT). It is not included in this repository.

## License
MIT
