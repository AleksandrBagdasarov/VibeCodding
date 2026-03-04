# Cognitive Project Manager - Development Commands

# ==============================================================================
# Quick Start Commands
# ==============================================================================

.PHONY: help setup start stop test clean

help:
	@echo "Cognitive Project Manager - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make setup       - Initial setup (install deps, start docker, migrate)"
	@echo "  make install     - Install Python dependencies"
	@echo ""
	@echo "Development:"
	@echo "  make start       - Start development server"
	@echo "  make docker-up   - Start Docker services (PostgreSQL, Redis)"
	@echo "  make docker-down - Stop Docker services"
	@echo "  make migrate     - Apply database migrations"
	@echo "  make create-user - Create superuser"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test        - Run tests"
	@echo "  make test-cov    - Run tests with coverage report"
	@echo "  make type-check  - Run mypy type checking"
	@echo "  make lint        - Run linter"
	@echo "  make format      - Format code"
	@echo "  make check       - Run all quality checks"
	@echo ""
	@echo "Database:"
	@echo "  make db-shell    - Open database shell"
	@echo "  make db-backup   - Backup database"
	@echo "  make db-reset    - Reset database (WARNING: deletes data)"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean       - Clean cache files"
	@echo "  make clean-all   - Clean everything including Docker volumes"

# ==============================================================================
# Setup Commands
# ==============================================================================

setup: install docker-up migrate create-user
	@echo "✅ Setup complete! Run 'make start' to begin development"

install:
	@echo "📦 Installing dependencies..."
	uv pip install -e ".[dev]"

# ==============================================================================
# Development Commands
# ==============================================================================

start:
	@echo "🚀 Starting development server..."
	python manage.py runserver

docker-up:
	@echo "🐳 Starting Docker services..."
	docker-compose up -d
	@echo "⏳ Waiting for services to be ready..."
	timeout /t 5 /nobreak
	@docker-compose ps

docker-down:
	@echo "🛑 Stopping Docker services..."
	docker-compose down

migrate:
	@echo "📊 Applying migrations..."
	python manage.py migrate

makemigrations:
	@echo "📝 Creating migrations..."
	python manage.py makemigrations

create-user:
	@echo "👤 Creating superuser..."
	python manage.py createsuperuser

shell:
	python manage.py shell

# ==============================================================================
# Testing & Quality Commands
# ==============================================================================

test:
	@echo "🧪 Running tests..."
	pytest

test-cov:
	@echo "🧪 Running tests with coverage..."
	pytest --cov --cov-report=html
	@echo "📊 Coverage report: htmlcov/index.html"

test-fast:
	@echo "⚡ Running fast tests..."
	pytest -m "not slow"

type-check:
	@echo "🔍 Type checking..."
	mypy .

lint:
	@echo "🔍 Linting..."
	ruff check .

lint-fix:
	@echo "🔧 Fixing lint issues..."
	ruff check --fix .

format:
	@echo "✨ Formatting code..."
	ruff format .

check: type-check lint test
	@echo "✅ All checks passed!"
	python manage.py check

# ==============================================================================
# Database Commands
# ==============================================================================

db-shell:
	docker-compose exec postgres psql -U postgres -d cognitive_pm

db-django-shell:
	python manage.py dbshell

db-backup:
	@echo "💾 Backing up database..."
	docker-compose exec -T postgres pg_dump -U postgres cognitive_pm > backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "✅ Backup created"

db-reset:
	@echo "⚠️  WARNING: This will delete all data!"
	@pause
	docker-compose down -v
	docker-compose up -d
	timeout /t 5 /nobreak
	python manage.py migrate
	@echo "✅ Database reset complete"

# ==============================================================================
# Cleanup Commands
# ==============================================================================

clean:
	@echo "🧹 Cleaning cache files..."
	@for /d /r . %d in (__pycache__) do @if exist "%d" rd /s /q "%d"
	@if exist .pytest_cache rd /s /q .pytest_cache
	@if exist .mypy_cache rd /s /q .mypy_cache
	@if exist .ruff_cache rd /s /q .ruff_cache
	@if exist htmlcov rd /s /q htmlcov
	@if exist .coverage del .coverage
	@echo "✅ Clean complete"

clean-all: clean docker-down
	@echo "🧹 Cleaning everything..."
	docker-compose down -v
	@echo "✅ All clean"

# ==============================================================================
# Documentation
# ==============================================================================

docs:
	@echo "📚 Opening API documentation..."
	start http://localhost:8000/api/docs/

# ==============================================================================
# Production Commands
# ==============================================================================

prod-check:
	@echo "🔒 Running production checks..."
	python manage.py check --deploy
	@echo "✅ Production ready!"

collectstatic:
	@echo "📦 Collecting static files..."
	python manage.py collectstatic --noinput
