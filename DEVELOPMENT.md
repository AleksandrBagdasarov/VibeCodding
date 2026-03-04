# 🚀 Development Setup Guide

## Quick Start (5 minutes)

### 1. Prerequisites

- Python 3.11+
- Docker & Docker Compose
- Git
- uv (Python package manager) - recommended, or use pip

### 2. Clone and Setup

```powershell
# Clone repository
git clone <your-repo-url>
cd cognitive_project_manager

# Copy environment template
cp .env.example .env

# Edit .env and set your OPENAI_API_KEY (required for LLM features)
notepad .env
```

### 3. Start Infrastructure

```powershell
# Start PostgreSQL and Redis
docker-compose up -d

# Verify services are running
docker-compose ps
```

### 4. Install Dependencies

Using `uv` (recommended):
```powershell
uv pip install -e ".[dev]"
```

Or using `pip`:
```powershell
pip install -e ".[dev]"
```

### 5. Apply Migrations

```powershell
python manage.py migrate
python manage.py createsuperuser
```

### 6. Run Development Server

```powershell
python manage.py runserver
```

🎉 **You're ready!** Visit:
- API: http://localhost:8000/api/
- Admin: http://localhost:8000/admin/
- API Docs: http://localhost:8000/api/docs/

---

## Development Workflow

### Running Tests

```powershell
# Run all tests
pytest

# Run with coverage
pytest --cov

# Run specific test file
pytest tests/test_user_auth.py

# Run only fast tests
pytest -m "not slow"
```

### Type Checking

```powershell
# Check all files
mypy .

# Check specific module
mypy manager/user/
```

### Code Formatting & Linting

```powershell
# Format code
ruff format .

# Lint code
ruff check .

# Auto-fix issues
ruff check --fix .
```

### Database Management

```powershell
# Create migration
python manage.py makemigrations

# Apply migration
python manage.py migrate

# Rollback migration
python manage.py migrate <app_name> <migration_name>

# Show migration status
python manage.py showmigrations
```

### API Documentation

After starting the server:
- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

---

## Project Structure

```
cognitive_project_manager/
├── manager/                    # Django project root
│   ├── settings/              # Environment-specific settings
│   │   ├── base.py           # Shared configuration
│   │   ├── development.py    # Dev overrides
│   │   └── production.py     # Prod configuration
│   ├── user/                 # User management app
│   ├── project/              # Project/Goal app
│   ├── story/                # Story/Narrative app
│   └── board/                # Task/DAG app
├── tests/                    # Test suite
├── docker/                   # Docker configuration
├── .env                      # Environment variables (never commit!)
├── docker-compose.yml        # Infrastructure services
├── mypy.ini                  # Type checking config
├── pytest.ini                # Test configuration
└── pyproject.toml            # Project dependencies

```

---

## Common Tasks

### Create a New App

```powershell
cd manager
python ../manage.py startapp <app_name>

# Then update:
# 1. <app_name>/apps.py - set proper name
# 2. manager/settings/base.py - add to LOCAL_APPS
```

### Add New Dependency

Using uv:
```powershell
uv pip install <package>
# Then add to pyproject.toml dependencies
```

### Database Backup & Restore

```powershell
# Backup
docker-compose exec -T postgres pg_dump -U postgres cognitive_pm > backup.sql

# Restore
docker-compose exec -T postgres psql -U postgres -d cognitive_pm < backup.sql
```

### Access Database Shell

```powershell
# Django shell
python manage.py shell

# PostgreSQL shell
docker-compose exec postgres psql -U postgres -d cognitive_pm

# Django DB shell
python manage.py dbshell
```

### Clean Everything

```powershell
# Stop containers
docker-compose down

# Remove volumes (deletes database!)
docker-compose down -v

# Clean Python cache
Remove-Item -Recurse -Force __pycache__, .pytest_cache, .mypy_cache, .ruff_cache
```

---

## Environment Variables

Key variables in `.env`:

| Variable | Description | Default |
|----------|-------------|---------|
| `DJANGO_ENVIRONMENT` | Environment mode | `development` |
| `DEBUG` | Enable debug mode | `True` |
| `SECRET_KEY` | Django secret key | (auto-generated) |
| `DB_NAME` | Database name | `cognitive_pm` |
| `DB_USER` | Database user | `postgres` |
| `DB_PASSWORD` | Database password | `postgres` |
| `OPENAI_API_KEY` | OpenAI API key | **(required)** |
| `OPENAI_MODEL_NAME` | Model to use | `gpt-4-turbo-preview` |

See `.env.example` for complete list.

---

## Troubleshooting

### Database Connection Error

```powershell
# Check if Docker is running
docker ps

# Restart services
docker-compose restart

# Check logs
docker-compose logs postgres
```

### Port Already in Use

Change ports in `.env`:
```env
DB_PORT=5433
```

### Import Errors

```powershell
# Reinstall dependencies
uv pip install -e ".[dev]"

# Clear Python cache
Remove-Item -Recurse -Force __pycache__
```

### Migration Conflicts

```powershell
# Show migration status
python manage.py showmigrations

# If needed, fake a migration
python manage.py migrate --fake <app_name> <migration_name>
```

---

## Code Quality Standards

✅ **Before Committing:**

1. **Type Check**: `mypy .` (must pass)
2. **Lint**: `ruff check .` (must pass)
3. **Format**: `ruff format .`
4. **Tests**: `pytest` (must pass with 80%+ coverage)
5. **Django Check**: `python manage.py check` (no errors)

---

## Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [DRF Documentation](https://www.django-rest-framework.org/)
- [Langchain Documentation](https://python.langchain.com/)
- [Project README](README.md)
- [Contributing Guide](CONTRIBUTING.md)
- [Style Guide](STYLE_GUIDE.md)

---

## Getting Help

- Check module READMEs in each app directory
- Review [CONTRIBUTING.md](CONTRIBUTING.md) for coding standards
- Check existing tests for examples
- Review [ENTERPRISE_SETUP.md](ENTERPRISE_SETUP.md) for architecture decisions
