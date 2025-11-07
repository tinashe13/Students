.PHONY: help install up down logs migrate migrate-down migration seed test lint format pre-commit clean

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install Python dependencies
	pip install --upgrade pip
	pip install -e ".[dev]"
	pre-commit install

up: ## Start all services with Docker Compose
	docker-compose up -d

down: ## Stop all services
	docker-compose down

logs: ## Tail logs from all services
	docker-compose logs -f

logs-app: ## Tail logs from app service only
	docker-compose logs -f app

migrate: ## Run database migrations
	docker-compose exec app alembic upgrade head

migrate-down: ## Rollback last migration
	docker-compose exec app alembic downgrade -1

migration: ## Create a new migration (use: make migration msg="description")
	docker-compose exec app alembic revision --autogenerate -m "$(msg)"

seed: ## Load seed data
	docker-compose exec app python scripts/seed_data.py

shell: ## Open a Python shell in the app container
	docker-compose exec app python

db-shell: ## Open psql shell
	docker-compose exec postgres psql -U students_hub -d students_hub

redis-cli: ## Open Redis CLI
	docker-compose exec redis redis-cli

test: ## Run tests
	pytest tests/ -v

test-coverage: ## Run tests with coverage report
	pytest tests/ --cov=app --cov-report=html --cov-report=term-missing

test-integration: ## Run integration tests
	pytest tests/integration/ -v -m integration

test-load: ## Run load tests
	locust -f tests/load/locustfile.py

lint: ## Run linters
	ruff check app/
	mypy app/

format: ## Format code
	ruff format app/
	ruff check --fix app/

pre-commit: ## Run pre-commit hooks on all files
	pre-commit run --all-files

clean: ## Clean up cache and build artifacts
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/ .coverage

build: ## Build Docker image
	docker build -t students-hub:latest .

push: ## Push Docker image (set REGISTRY env var)
	docker tag students-hub:latest $(REGISTRY)/students-hub:latest
	docker push $(REGISTRY)/students-hub:latest

deploy-dev: ## Deploy to dev environment
	kubectl apply -f deploy/k8s/dev/

deploy-prod: ## Deploy to production environment
	helm upgrade --install students-hub deploy/helm/students-hub -f deploy/helm/values.prod.yaml

restart: ## Restart app service
	docker-compose restart app

rebuild: ## Rebuild and restart app service
	docker-compose up -d --build app

psql-dump: ## Dump database to file
	docker-compose exec -T postgres pg_dump -U students_hub students_hub > backup_$(shell date +%Y%m%d_%H%M%S).sql

psql-restore: ## Restore database from file (use: make psql-restore file=backup.sql)
	docker-compose exec -T postgres psql -U students_hub students_hub < $(file)

