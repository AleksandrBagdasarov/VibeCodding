# 🚀 Quick Start - First Time Setup

## Prerequisites Check ✅

Before starting, ensure you have:
- [ ] Python 3.11 or higher installed
- [ ] Docker Desktop installed and running
- [ ] Git installed
- [ ] Text editor (VS Code recommended)

---

## Step-by-Step Setup (10 minutes)

### 1️⃣ Environment Configuration

```powershell
# Copy the environment template
Copy-Item .env.example .env

# Open and edit .env file
notepad .env
```

**IMPORTANT**: Set your `OPENAI_API_KEY` in `.env`:
```env
OPENAI_API_KEY=sk-your-actual-key-here
```

---

### 2️⃣ Start Docker Services

```powershell
# Start PostgreSQL and Redis
docker-compose up -d

# Verify services are running
docker-compose ps
```

You should see:
- ✅ `cognitive_pm_postgres` - running
- ✅ `cognitive_pm_redis` - running

---

### 3️⃣ Install Python Dependencies

**Option A: Using uv (recommended)**
```powershell
uv pip install -e ".[dev]"
```

**Option B: Using pip**
```powershell
pip install -e ".[dev]"
```

This installs:
- Django 5.0+
- Django REST Framework
- JWT Authentication
- PostgreSQL drivers
- Redis clients
- Langchain & OpenAI
- Testing tools (pytest)
- Type checking (mypy)
- Linting (ruff)

---

### 4️⃣ Database Setup

```powershell
# Create initial migrations for the User model
python manage.py makemigrations

# Apply all migrations
python manage.py migrate

# Create a superuser account
python manage.py createsuperuser
```

Follow the prompts:
- **Email**: your-email@example.com
- **Password**: (enter a secure password)
- **Full name**: (optional)

---

### 5️⃣ Verify Installation

```powershell
# Run Django system check
python manage.py check

# Run tests (should all pass)
pytest

# (Optional) Type check
mypy .

# (Optional) Lint check
ruff check .
```

---

### 6️⃣ Start Development Server

```powershell
python manage.py runserver
```

You should see:
```
[Settings] Loaded development configuration
[Development] Using development settings
...
Starting development server at http://127.0.0.1:8000/
```

---

## 🎉 Success! Visit Your App

Open your browser and visit:

| URL | Description |
|-----|-------------|
| **http://localhost:8000/admin/** | Django Admin Panel |
| **http://localhost:8000/api/** | REST API Root |
| **http://localhost:8000/api/docs/** | Interactive API Documentation (Swagger) |
| **http://localhost:8000/api/redoc/** | Clean API Documentation (ReDoc) |

---

## 🧪 Test the API

### Register a New User

```powershell
curl -X POST http://localhost:8000/api/auth/register/ `
  -H "Content-Type: application/json" `
  -d '{
    "email": "testuser@example.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!",
    "full_name": "Test User"
  }'
```

### Login and Get JWT Token

```powershell
curl -X POST http://localhost:8000/api/auth/login/ `
  -H "Content-Type: application/json" `
  -d '{
    "email": "testuser@example.com",
    "password": "TestPass123!"
  }'
```

You'll receive:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Get Current User Info

```powershell
curl http://localhost:8000/api/auth/me/ `
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 📚 What's Available Now?

### ✅ Authentication System
- User registration
- JWT login/logout
- Password management
- Profile management

### ✅ API Documentation
- Auto-generated OpenAPI 3.0 schema
- Interactive Swagger UI
- Clean ReDoc interface

### ✅ Development Tools
- PostgreSQL database
- Redis for caching
- Type checking (mypy)
- Testing framework (pytest)
- Code formatting (ruff)

### 🔜 Coming Next
- Project/Goal management (Module 01)
- Story/Narrative system (Module 02)
- Smart Task DAG (Module 03)
- LLM integration services

---

## 🛠️ Common Commands

```powershell
# Development
python manage.py runserver          # Start server
python manage.py shell              # Django shell
python manage.py makemigrations     # Create migrations
python manage.py migrate            # Apply migrations

# Docker
docker-compose up -d                # Start services
docker-compose down                 # Stop services
docker-compose logs -f              # View logs
docker-compose ps                   # Check status

# Testing & Quality
pytest                              # Run tests
pytest --cov                        # With coverage
mypy .                             # Type check
ruff check .                       # Lint
ruff format .                      # Format code

# Database
python manage.py dbshell           # PostgreSQL shell
python manage.py showmigrations    # Migration status
```

---

## ❓ Troubleshooting

### Docker Services Not Starting
```powershell
# Check Docker is running
docker ps

# Restart services
docker-compose restart

# View logs for errors
docker-compose logs
```

### Database Connection Error
```powershell
# Wait a bit for PostgreSQL to fully start
timeout /t 10

# Check if PostgreSQL is ready
docker-compose exec postgres pg_isready
```

### Import Errors
```powershell
# Reinstall dependencies
pip install -e ".[dev]"

# Clear Python cache
Get-ChildItem -Path . -Filter '__pycache__' -Recurse | Remove-Item -Force -Recurse
```

### Port Already in Use

Edit `.env` and change ports:
```env
DB_PORT=5433
REDIS_PORT=6380
```

Then restart:
```powershell
docker-compose down
docker-compose up -d
```

---

## 📖 Next Steps

1. **Read the Documentation**
   - [DEVELOPMENT.md](DEVELOPMENT.md) - Developer guide
   - [ENTERPRISE_SETUP.md](ENTERPRISE_SETUP.md) - Architecture decisions
   - [SETUP_SUMMARY.md](SETUP_SUMMARY.md) - What's implemented

2. **Explore the Code**
   - `manager/user/` - User authentication
   - `manager/settings/` - Configuration
   - `tests/` - Test examples

3. **Start Building**
   - Review [manager/project/README.md](manager/project/README.md) for Module 01
   - Follow [CONTRIBUTING.md](CONTRIBUTING.md) for coding standards
   - Check [STYLE_GUIDE.md](STYLE_GUIDE.md) for UI guidelines

---

## 🆘 Need Help?

- Check [DEVELOPMENT.md](DEVELOPMENT.md) for detailed guides
- Review existing tests in `tests/` for examples
- Read module READMEs for requirements
- Follow SOLID principles from [CONTRIBUTING.md](CONTRIBUTING.md)

---

**You're all set!** 🎉

The enterprise-level foundation is complete. Time to build amazing features! 🚀
