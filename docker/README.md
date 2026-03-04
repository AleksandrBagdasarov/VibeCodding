# ==============================================================================
# Docker Documentation for Cognitive Project Manager
# ==============================================================================

## Quick Start

### Start all services (PostgreSQL + Redis)
```bash
docker-compose up -d
```

### Start with PgAdmin (database UI)
```bash
docker-compose --profile tools up -d
```

### Stop all services
```bash
docker-compose down
```

### Stop and remove volumes (CAUTION: deletes data)
```bash
docker-compose down -v
```

## Service URLs

- **PostgreSQL**: `localhost:5432`
  - Username: `postgres` (or from .env)
  - Password: `postgres` (or from .env)
  - Database: `cognitive_pm`

- **Redis**: `localhost:6379`

- **PgAdmin** (if started with --profile tools): `http://localhost:5050`
  - Email: `admin@cognitivepm.com`
  - Password: `admin`

## Useful Commands

### View logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f postgres
docker-compose logs -f redis
```

### Execute commands in containers
```bash
# PostgreSQL shell
docker-compose exec postgres psql -U postgres -d cognitive_pm

# Redis CLI
docker-compose exec redis redis-cli
```

### Backup database
```bash
docker-compose exec -T postgres pg_dump -U postgres cognitive_pm > backup.sql
```

### Restore database
```bash
docker-compose exec -T postgres psql -U postgres -d cognitive_pm < backup.sql
```

## Configuration

All configuration is done via environment variables in `.env` file:

```env
DB_NAME=cognitive_pm
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
REDIS_HOST=localhost
REDIS_PORT=6379
```

## Troubleshooting

### Port already in use
If you get "port already in use" error, change the ports in `.env`:
```env
DB_PORT=5433
REDIS_PORT=6380
```

### Connection refused
1. Check if containers are running: `docker-compose ps`
2. Check logs: `docker-compose logs`
3. Verify ports: `docker-compose port postgres 5432`

### Reset everything
```bash
docker-compose down -v
docker-compose up -d
```
