.PHONY: help install install-dev lint format test clean

# Default target
help: ## Show this help message
	@echo "Video Trimmer Development Commands"
	@echo "=================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Frontend commands
frontend-install: ## Install frontend dependencies
	cd frontend && npm install

frontend-dev: ## Start frontend development server
	cd frontend && npm run dev

frontend-build: ## Build frontend for production
	cd frontend && npm run build

frontend-lint: ## Run frontend linting
	cd frontend && npm run lint

# Backend commands
backend-install: ## Install backend dependencies
	cd backend && pip install -r requirements.txt

backend-install-dev: ## Install backend development dependencies
	cd backend && pip install -r requirements-dev.txt

backend-dev: ## Start backend development server
	cd backend && python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

backend-test: ## Run backend tests
	cd backend && pytest

backend-lint: ## Run backend linting
	cd backend && ruff check src/ tests/

backend-format: ## Format backend code
	cd backend && ruff format src/ tests/

# Combined commands
install: frontend-install backend-install ## Install all dependencies

install-dev: frontend-install backend-install-dev ## Install all development dependencies

lint: frontend-lint backend-lint ## Run all linting

format: backend-format ## Format all code

test: backend-test ## Run all tests

clean: ## Clean build artifacts
	cd frontend && rm -rf node_modules dist
	cd backend && rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
