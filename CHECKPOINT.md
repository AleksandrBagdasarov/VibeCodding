# 🔖 Architecture Decisions - Checkpoint Log

**Project**: Cognitive Project Manager  
**Phase**: Enterprise Foundation Setup  
**Date**: 2026-03-04  
**Status**: ✅ Complete

---

## 🎯 Overview

This document logs all architectural decisions made during the enterprise-level setup phase. Following the "Python way" - decisions were made pragmatically with justification documented here for team alignment.

---

## 📝 Key Decisions & Rationale

### Decision 1: Settings Structure (Environment-Based)

**Approach Chosen**: Split settings into base/development/production modules  
**Alternative Considered**: Single settings.py with environment variables  
**Rationale**:
- ✅ Clear separation of concerns
- ✅ Easy to understand what changes per environment
- ✅ Reduces chance of production misconfiguration
- ✅ Aligns with 12-factor app methodology
- ✅ Easier to audit security settings

**Location**: `manager/settings/`

---

### Decision 2: User Authentication (Email vs Username)

**Approach Chosen**: Email-based authentication with custom User model  
**Alternative Considered**: Default Django username authentication  
**Rationale**:
- ✅ Modern UX expectation (no username to remember)
- ✅ Email is unique identifier anyway
- ✅ Simplifies user registration flow
- ✅ Easier integration with enterprise SSO (future)
- ✅ UUID primary keys for better distributed systems support

**Location**: `manager/user/models.py`

---

### Decision 3: API Authentication (JWT vs Session)

**Approach Chosen**: JWT tokens via `djangorestframework-simplejwt`  
**Alternative Considered**: Session-based authentication  
**Rationale**:
- ✅ Stateless (scalable for multiple servers)
- ✅ Works across domains (mobile apps, SPAs)
- ✅ Industry standard for REST APIs
- ✅ Easy to implement refresh token rotation
- ✅ No session storage overhead

**Configuration**: 30-minute access token, 7-day refresh token with rotation

---

### Decision 4: Database (PostgreSQL via Docker)

**Approach Chosen**: PostgreSQL 16 in Docker container  
**Alternative Considered**: SQLite for development  
**Rationale**:
- ✅ Production parity (avoid SQLite limitations)
- ✅ Supports advanced features (JSON, full-text search)
- ✅ pgvector extension for future AI features
- ✅ Proper transaction isolation
- ✅ Better concurrent access handling
- ✅ Easy to reset with Docker volumes

**Note**: SQLite is available in development.py as fallback option

---

### Decision 5: Caching & Channels (Redis)

**Approach Chosen**: Redis for both caching and Django Channels  
**Alternative Considered**: Memcached for cache, separate message queue  
**Rationale**:
- ✅ Single infrastructure component (simpler)
- ✅ Channels officially supports Redis
- ✅ Persistent storage option if needed
- ✅ Pub/sub for real-time features
- ✅ Fast and reliable

**Note**: Development mode uses in-memory channel layer (no Redis required)

---

### Decision 6: API Documentation (drf-spectacular)

**Approach Chosen**: drf-spectacular for OpenAPI 3.0  
**Alternative Considered**: drf-yasg (OpenAPI 2.0)  
**Rationale**:
- ✅ OpenAPI 3.0 is current standard
- ✅ Better schema generation
- ✅ Active maintenance
- ✅ Better client code generation
- ✅ Supports latest DRF features

**Endpoints**: /api/docs/ (Swagger), /api/redoc/ (ReDoc)

---

### Decision 7: Type Checking (mypy --strict)

**Approach Chosen**: mypy in strict mode with django-stubs  
**Alternative Considered**: No type checking or relaxed mode  
**Rationale**:
- ✅ Catches bugs before runtime
- ✅ Better IDE support
- ✅ Self-documenting code
- ✅ Enterprise requirement for quality
- ✅ Forces better code architecture

**Configuration**: `mypy.ini` with per-module overrides for tests

---

### Decision 8: Testing (pytest-django)

**Approach Chosen**: pytest with pytest-django plugin  
**Alternative Considered**: Django's default TestCase  
**Rationale**:
- ✅ Better fixture system
- ✅ Async test support
- ✅ Better parametrization
- ✅ More readable test code
- ✅ Industry standard

**Coverage Requirement**: 80%+ code coverage enforced

---

### Decision 9: Code Quality (Ruff)

**Approach Chosen**: Ruff for linting and formatting  
**Alternative Considered**: Black + Flake8 + isort  
**Rationale**:
- ✅ 10-100x faster than traditional tools
- ✅ Single tool (simpler)
- ✅ Auto-fix capable
- ✅ Compatible with Black
- ✅ Growing adoption in Python community

**Configuration**: 100 character line length, Python 3.11 target

---

### Decision 10: Package Management (uv recommended)

**Approach Chosen**: Support both uv and pip  
**Alternative Considered**: Poetry, pipenv  
**Rationale**:
- ✅ uv is significantly faster
- ✅ pip is universal fallback
- ✅ pyproject.toml is standard
- ✅ No lock file complexity for library project
- ✅ Enterprise teams can use their preferred tool

**Note**: Dependencies declared in pyproject.toml

---

## 🏗️ Infrastructure Decisions

### Docker Compose Structure

**Services Included**:
1. PostgreSQL (required)
2. Redis (required)
3. PgAdmin (optional, profile: tools)

**Rationale**:
- Minimal required services for core functionality
- Optional tools don't clutter default setup
- Easy to extend with more services

### Network & Volumes

- **Network**: Isolated bridge network for security
- **Volumes**: Named volumes for data persistence
- **Health Checks**: Ensure services ready before app starts

---

## 🔒 Security Decisions

### Production Settings

**Hardened Features**:
- SECRET_KEY must come from environment (crashes if not set)
- DEBUG forced to False
- ALLOWED_HOSTS validation
- SSL/HTTPS enforcement
- Secure cookies
- HSTS enabled
- Content security headers
- Rate limiting on API

### Development Settings

**Relaxed Features**:
- ALLOWED_HOSTS accepts all (convenience)
- CORS allows all origins (local dev)
- Browsable API enabled (DRF)
- Detailed error messages
- No SSL requirement

---

## 📊 Testing Decisions

### Test Structure

```
tests/
├── unit/           # Unit tests (future)
├── integration/    # Integration tests (future)
├── api/            # API tests (started)
├── conftest.py     # Shared fixtures
└── test_*.py       # Test files
```

### Fixtures Strategy

**Shared Fixtures** (conftest.py):
- `api_client` - Unauthenticated DRF client
- `authenticated_client` - Pre-authenticated client
- `user` - Regular test user
- `superuser` - Admin test user

**Rationale**: Reduce boilerplate, consistent test data

---

## 🎨 Code Style Decisions

### Import Order

Following Ruff's isort:
1. Standard library
2. Django
3. Third-party
4. Local apps

### Type Hints

**Required**:
- All function signatures
- All class attributes
- Public API methods

**Optional**:
- Test functions (relaxed mypy rules)
- Migrations (ignored by mypy)

### Documentation

**Required**:
- Module docstrings
- Class docstrings
- Public method docstrings

**Format**: Google-style docstrings

---

## 📦 Dependency Decisions

### Why These Packages?

| Package | Reason | Alternatives Considered |
|---------|--------|------------------------|
| Django 5.0+ | Latest stable, async support | Django 4.x (older) |
| DRF | Industry standard REST API | Django Ninja (newer) |
| pydantic-settings | Type-safe config | django-environ |
| Channels | Official WebSocket support | Django-Socketio |
| Langchain | LLM abstraction layer | Direct OpenAI API |
| pytest | Modern testing | unittest |
| mypy | Static typing | No typing |
| ruff | Fast linting | flake8 + black + isort |

---

## 🚫 What We Didn't Do (And Why)

### 1. Celery for Background Tasks
**Reason**: Not needed yet. Will add when we have long-running tasks.  
**Alternative**: Can use Django Channels for simple async tasks.

### 2. Redis Sentinel/Cluster
**Reason**: Overkill for MVP. Single Redis instance sufficient.  
**Future**: Add when scaling horizontally.

### 3. Load Balancer Config
**Reason**: Single server deployment initially.  
**Future**: Nginx or cloud load balancer when needed.

### 4. CDN Integration
**Reason**: Static files served by WhiteNoise initially.  
**Future**: CloudFront or similar for production scale.

### 5. Monitoring/APM
**Reason**: Basic logging sufficient for development.  
**Future**: Add Sentry, DataDog, or New Relic for production.

---

## 🔄 Migration Strategy

### Initial Migrations

**Approach**: Create migrations after User model is defined  
**Rationale**: Custom user model must be set before first migration

**Command**:
```powershell
python manage.py makemigrations
python manage.py migrate
```

### Future Migrations

**Standard Flow**:
1. Modify models
2. `python manage.py makemigrations`
3. Review generated migration
4. Test migration on dev database
5. Apply: `python manage.py migrate`

---

## 📁 File Organization Decisions

### Settings Split

```
manager/settings/
├── __init__.py         # Auto-load based on env
├── base.py            # Shared configuration
├── development.py     # Dev overrides
└── production.py      # Prod configuration
```

**Rationale**: Clear separation, easy to audit

### App Structure

Each Django app follows:
```
app_name/
├── models.py          # Data models
├── serializers.py     # DRF serializers
├── views.py           # API views
├── urls.py            # URL routing
├── admin.py           # Admin config
├── apps.py            # App configuration
├── tests.py           # Tests (or tests/ directory)
└── README.md          # Module documentation
```

---

## 🎓 Lessons & Best Practices

### 1. Environment Variables
✅ **Do**: Use .env for local development  
❌ **Don't**: Commit .env to git  
📝 **Best Practice**: Provide .env.example with safe defaults

### 2. Database Configuration
✅ **Do**: Use Docker for PostgreSQL in development  
❌ **Don't**: Use SQLite in production  
📝 **Best Practice**: Same database in dev and prod

### 3. Type Hints
✅ **Do**: Use type hints everywhere  
❌ **Don't**: Use `Any` without good reason  
📝 **Best Practice**: mypy strict mode catches issues early

### 4. Testing
✅ **Do**: Write tests first (TDD)  
❌ **Don't**: Skip integration tests  
📝 **Best Practice**: Aim for 80%+ coverage

### 5. API Design
✅ **Do**: Use consistent naming conventions  
❌ **Don't**: Change URL structure frequently  
📝 **Best Practice**: Version API endpoints (/api/v1/)

---

## 🔮 Future Considerations

### When to Add

1. **Celery** - When background tasks take >30 seconds
2. **Redis Cluster** - When exceeding single Redis capacity
3. **Read Replicas** - When read queries dominate
4. **Elasticsearch** - When full-text search needs are complex
5. **S3/Object Storage** - When media files exceed local storage
6. **CDN** - When serving global users
7. **Load Balancer** - When serving >10k concurrent users

---

## ✅ Verification Checklist

Before moving to next phase:

- [x] Settings structured and tested
- [x] User model created and working
- [x] JWT authentication implemented
- [x] API documentation generated
- [x] Docker services running
- [x] Tests passing
- [x] Type checking passing
- [x] Linting passing
- [x] Documentation complete
- [x] .env.example provided
- [ ] Migrations created (next step)
- [ ] Superuser created (next step)

---

## 📊 Metrics & Standards

### Code Quality Targets

| Metric | Target | Current |
|--------|--------|---------|
| Test Coverage | 80%+ | TBD (after Module 01) |
| Type Coverage | 100% | 100% (mypy strict) |
| Lint Errors | 0 | 0 |
| Django Check | 0 warnings | TBD |

### Performance Targets

| Metric | Target |
|--------|--------|
| API Response Time | <200ms (p95) |
| Database Queries | <10 per request |
| Page Load Time | <2s |
| Test Suite | <30s |

---

## 🚀 Next Phase: Module 01 Implementation

**Focus**: Project/Goal Inception  
**Key Features**:
- Project model with team support
- Progress calculation
- LLM inception service
- API endpoints
- Integration tests

**Reference**: [manager/project/README.md](manager/project/README.md)

---

**End of Checkpoint**  
**Status**: ✅ Enterprise Foundation Complete  
**Next**: Begin Module 01 Implementation
