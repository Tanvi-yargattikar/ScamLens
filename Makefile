.PHONY: api frontend train audit
api:
	python -m uvicorn backend.app.main:app --reload --port 8000
frontend:
	cd frontend && npm run dev
train:
	python -m ml.models.train data/raw/spam.csv
audit:
	python -m ml.data.audit data/raw/spam.csv --format csv --output artifacts/results/dataset_audit.json
