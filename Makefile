PYTHON ?= python3
VENV_PYTHON := .venv/bin/python

.PHONY: setup setup-backend setup-frontend dev-backend dev-frontend test typecheck build serve docker-build docker-run api-contract test-frontend lint-frontend lint-backend test-browser test-integration
setup: setup-backend setup-frontend

setup-backend:
	$(PYTHON) -m venv .venv
	$(VENV_PYTHON) -m pip install --require-hashes --only-binary=:all: -r backend/requirements-dev.txt

setup-frontend:
	npm --prefix frontend ci

dev-backend:
	cd backend && ../$(VENV_PYTHON) -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

dev-frontend:
	npm --prefix frontend run dev

test:
	$(VENV_PYTHON) -m pytest backend/tests -q

typecheck:
	npm --prefix frontend run typecheck

test-frontend:
	npm --prefix frontend test

lint-frontend:
	npm --prefix frontend run lint

lint-backend:
	$(VENV_PYTHON) -m ruff check --isolated --select E4,E7,E9,F backend scripts frontend/tests/support

test-browser:
	npm --prefix frontend run test:browser

test-integration:
	npm --prefix frontend run test:integration

build:
	npm --prefix frontend run build

serve:
	APP_ENV=production STATIC_DIR="$(CURDIR)/frontend/dist" $(VENV_PYTHON) -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $${PORT:-10000} --workers 1 --log-level $${LOG_LEVEL:-info}

docker-build:
	docker build -t aquacompute:local .

docker-run:
	docker run --rm -p 10000:10000 -e PORT=10000 aquacompute:local

api-contract:
	$(VENV_PYTHON) scripts/export_openapi.py
	npx --yes openapi-typescript@7.13.0 docs/openapi.json --output frontend/src/api/schema.d.ts
