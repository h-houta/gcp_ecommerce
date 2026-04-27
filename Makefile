.PHONY: help lint test format deploy teardown upload-raw clean

PYTHON := python3
TERRAFORM := terraform
PROJECT_ROOT := $(shell pwd)
GCP_PROJECT := ecommerce-data-pipeline
GCS_RAW_BUCKET := ecommerce-data-lake-raw
GCS_CURATED_BUCKET := ecommerce-data-lake-curated

help:  ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Code Quality ────────────────────────────────────────────────────────────────

lint:  ## Run all linters (black check, isort check, flake8, mypy)
	black --check --diff dataflow/ cloud_functions/ tests/
	isort --check-only --diff dataflow/ cloud_functions/ tests/
	flake8 dataflow/ cloud_functions/ tests/
	mypy dataflow/ cloud_functions/

format:  ## Auto-format code with black + isort
	black dataflow/ cloud_functions/ tests/
	isort dataflow/ cloud_functions/ tests/

# ── Testing ─────────────────────────────────────────────────────────────────────

test:  ## Run unit tests with pytest
	$(PYTHON) -m pytest tests/ -v

test-coverage:  ## Run tests with HTML coverage report
	$(PYTHON) -m pytest tests/ -v --cov=dataflow --cov=cloud_functions --cov-report=html
	@echo "Coverage report: htmlcov/index.html"

# ── Data Preparation ────────────────────────────────────────────────────────────

anonymize:  ## Hash PII in raw data before any uploads
	$(PYTHON) scripts/anonymize_data.py

# ── GCP Deployment ──────────────────────────────────────────────────────────────

init:  ## Initialize Terraform
	cd terraform && $(TERRAFORM) init

plan:  ## Terraform plan (dry run)
	cd terraform && $(TERRAFORM) plan -out=tfplan

deploy:  ## Full deploy: Terraform apply + upload raw data
	cd terraform && $(TERRAFORM) apply -auto-approve
	bash scripts/upload_to_gcs.sh
	@echo "Infrastructure deployed and data uploaded"

upload-raw:  ## Upload raw data to GCS raw bucket
	bash scripts/upload_to_gcs.sh

teardown:  ## Destroy ALL GCP resources (irreversible!)
	bash scripts/teardown.sh

# ── Utilities ────────────────────────────────────────────────────────────────────

clean:  ## Remove build artifacts and caches
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name htmlcov -exec rm -rf {} + 2>/dev/null || true
	rm -rf dist/ build/ *.egg-info/
	@echo "Cleaned"

install-dev:  ## Install all dev dependencies
	pip install -e ".[dev]"
