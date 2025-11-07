# Getting Started with Students Hub

## Quick Start

### Prerequisites

- Python 3.12+
- Docker & Docker Compose
- Git

### 1. Clone and Setup

```bash
# Clone repository
git clone <repository-url>
cd students-hub

# Copy environment variables
cp .env.example .env

# Edit .env and set your configuration
# At minimum, set SECRET_KEY:
# SECRET_KEY=$(openssl rand -hex 32)
```

### 2. Start Infrastructure

```bash
# Start all services (PostgreSQL, Redis, Kafka, MinIO, Keycloak, etc.)
docker-compose up -d

# Wait for services to be healthy
docker-compose ps
```

### 3. Install Dependencies

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

### 4. Initialize Database

```bash
# Run migrations
alembic upgrade head

# Seed database with test data
python scripts/seed_data.py
```

### 5. Start Application

```bash
# Development mode with hot reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Access Application

- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Grafana**: http://localhost:3000 (admin/admin)
- **Jaeger UI**: http://localhost:16686
- **MinIO Console**: http://localhost:9001 (minioadmin/minioadmin)
- **Keycloak**: http://localhost:8080 (admin/admin)

## Test Accounts

After seeding:

- **Admin**: admin@studentshub.com / admin123
- **Landlord**: landlord@example.com / password123
- **Students**: student1-5@university.edu / student123

## API Overview

### Authentication
```bash
# Register new user
curl -X POST http://localhost:8000/api/v1/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "password": "SecurePass123",
    "first_name": "John",
    "last_name": "Doe",
    "role": "student"
  }'

# Login
curl -X POST http://localhost:8000/api/v1/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student1@university.edu",
    "password": "student123"
  }'
```

### Properties
```bash
# List properties
curl http://localhost:8000/api/v1/properties

# Search properties
curl "http://localhost:8000/api/v1/search/properties?query=apartment&city=Lagos&min_price=200000&max_price=500000"

# Get property details
curl http://localhost:8000/api/v1/properties/{property_id}
```

### Bookings
```bash
# Hold a property
curl -X POST http://localhost:8000/api/v1/bookings/hold \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "{property_id}",
    "move_in_date": "2024-09-01T00:00:00Z",
    "duration_months": 12
  }'

# Confirm booking (after payment)
curl -X POST http://localhost:8000/api/v1/bookings/{booking_id}/confirm \
  -H "Content-Type: application/json" \
  -d '{
    "payment_id": "{payment_id}"
  }'
```

## Development Workflow

### Running Tests

```bash
# Unit tests
pytest tests/unit/ -v

# Integration tests
pytest tests/integration/ -v -m integration

# All tests with coverage
make test-coverage

# Load tests
make test-load
```

### Code Quality

```bash
# Format code
make format

# Lint code
make lint

# Run all pre-commit hooks
make pre-commit
```

### Database Operations

```bash
# Create new migration
make migration msg="add new table"

# Apply migrations
make migrate

# Rollback migration
make migrate-down

# Access database shell
make db-shell
```

### Docker Operations

```bash
# View logs
make logs

# Restart application
make restart

# Rebuild application
make rebuild

# Stop all services
make down

# Clean up everything
make down
docker volume prune -f
```

## Project Structure

```
students-hub/
├── app/                      # Application code
│   ├── main.py              # FastAPI app entry point
│   ├── settings.py          # Configuration
│   ├── telemetry.py         # OpenTelemetry setup
│   ├── middleware/          # Custom middleware
│   │   ├── auth.py
│   │   ├── correlation_id.py
│   │   ├── rate_limit.py
│   │   └── rbac.py
│   ├── common/              # Shared utilities
│   │   ├── dto.py
│   │   ├── events.py
│   │   ├── security.py
│   │   ├── storage.py
│   │   └── cache.py
│   ├── db/                  # Database
│   │   ├── base.py
│   │   └── migrations/
│   ├── api/                 # API routing
│   │   └── v1/router.py
│   └── domain/              # Business domains
│       ├── users/
│       ├── properties/
│       ├── search/
│       ├── bookings/
│       ├── payments/
│       ├── messaging/
│       ├── security_reg/
│       ├── events/
│       ├── ticketing/
│       ├── orders/
│       └── analytics/
├── tests/                   # Tests
│   ├── unit/
│   ├── integration/
│   └── load/
├── scripts/                 # Utility scripts
│   └── seed_data.py
├── ops/                     # Observability configs
│   ├── grafana/
│   ├── prometheus/
│   ├── jaeger/
│   └── loki/
├── deploy/                  # Deployment
│   ├── k8s/
│   └── helm/
├── docs/                    # Documentation
│   ├── ARCHITECTURE.md
│   ├── MICROSERVICE_EXTRACTION.md
│   └── GETTING_STARTED.md
├── docker-compose.yml       # Local development
├── Dockerfile              # App container
├── pyproject.toml          # Dependencies
├── alembic.ini             # Migration config
├── Makefile                # Common commands
└── README.md               # Overview
```

## Environment Variables

Key configuration options in `.env`:

### Application
```env
APP_NAME=Students Hub
SECRET_KEY=<generate-with-openssl-rand-hex-32>
DEBUG=true
LOG_LEVEL=INFO
```

### Database
```env
DATABASE_URL=postgresql+asyncpg://students_hub:dev_password@localhost:5432/students_hub
```

### Redis
```env
REDIS_URL=redis://localhost:6379/0
```

### Authentication
```env
JWT_ALGORITHM=RS256
JWT_ISSUER=http://localhost:8080/realms/students-hub
SESSION_TIMEOUT_MINUTES=60
```

### Payment Providers
```env
STRIPE_API_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

### Feature Flags
```env
FEATURE_ELASTICSEARCH=false
FEATURE_WEBSOCKET_CHAT=true
FEATURE_PAYMENT_STRIPE=true
```

## Common Issues

### Port Conflicts
If ports are already in use:
```bash
# Check what's using the port
lsof -i :8000  # On Mac/Linux
netstat -ano | findstr :8000  # On Windows

# Stop the service or change ports in docker-compose.yml
```

### Database Connection Issues
```bash
# Ensure PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Recreate database
docker-compose down
docker volume rm students_postgres_data
docker-compose up -d postgres
```

### Permission Issues (Linux/Mac)
```bash
# Fix file permissions
sudo chown -R $USER:$USER .

# Fix docker socket
sudo chmod 666 /var/run/docker.sock
```

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Read Architecture**: See [docs/ARCHITECTURE.md](ARCHITECTURE.md)
3. **Run Tests**: `make test`
4. **Check Monitoring**: Visit Grafana at http://localhost:3000
5. **Review Code**: Start with `app/domain/users/` as an example

## Getting Help

- Check documentation in `/docs`
- Review test files for usage examples
- Check logs: `make logs`
- Review OpenAPI docs: http://localhost:8000/docs

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests: `make test`
4. Run linting: `make lint`
5. Format code: `make format`
6. Submit a pull request

## Production Deployment

See deployment guides:
- Kubernetes: `deploy/k8s/README.md`
- Helm: `deploy/helm/README.md`

For production:
- Use strong `SECRET_KEY`
- Set `DEBUG=false`
- Configure proper database credentials
- Set up SSL/TLS
- Configure proper CORS origins
- Set up monitoring alerts
- Configure backup strategy

