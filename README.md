# Students Hub

A FastAPI-based monolithic application designed with microservice-ready architecture for managing student housing, events, and services.

## Architecture

This application follows Domain-Driven Design (DDD) principles with clear module boundaries that can be extracted into microservices in the future.

### Modules

- **Users**: User management, OAuth integration, role-based access
- **Properties**: Property listings, amenities, availability, media
- **Search**: Property search (PostgreSQL FTS + optional Elasticsearch)
- **Bookings**: Booking management, lease creation
- **Payments**: Payment processing, Stripe/Paystack integration
- **Messaging**: WebSocket chat and notifications
- **Security Registration**: Student registration with security providers
- **Events**: Event management and approval workflow
- **Ticketing**: Ticket sales with concurrency control
- **Orders**: Checkout and order management
- **Analytics**: Usage analytics and reporting

## Technology Stack

- **Runtime**: Python 3.12+
- **Framework**: FastAPI (async)
- **ORM**: SQLAlchemy 2.x (async)
- **Validation**: Pydantic v2
- **Migrations**: Alembic
- **Server**: Uvicorn
- **Database**: PostgreSQL (with schema-per-module)
- **Cache**: Redis
- **Storage**: MinIO (S3-compatible)
- **Auth**: Keycloak (OIDC)
- **Messaging**: Kafka/RabbitMQ
- **Search**: Elasticsearch (optional)
- **Observability**: OpenTelemetry, Prometheus, Grafana, Jaeger, Loki

## Prerequisites

- Python 3.12+
- Docker & Docker Compose
- Make

## Quick Start

### For Windows Users
See **[WINDOWS_SETUP.md](WINDOWS_SETUP.md)** for Windows-specific instructions using PowerShell.

### For Linux/Mac Users

1. **Clone and setup**:
   ```bash
   git clone <repo-url>
   cd students-hub
   cp .env.example .env
   ```

2. **Start services**:
   ```bash
   make up
   # Or: docker-compose up -d
   ```

3. **Run migrations**:
   ```bash
   make migrate
   # Or: alembic upgrade head
   ```

4. **Load seed data**:
   ```bash
   make seed
   # Or: python scripts/seed_data.py
   ```

5. **Access the application**:
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Grafana: http://localhost:3000
   - Jaeger: http://localhost:16686

## Development

### Local Setup

```bash
# Install dependencies
make install

# Run pre-commit hooks
make pre-commit

# Run tests
make test

# Run linting
make lint

# Format code
make format
```

### Database Migrations

```bash
# Create a new migration
make migration msg="description"

# Apply migrations
make migrate

# Rollback last migration
make migrate-down
```

## Project Structure

```
students-hub/
├── app/                    # Application code
│   ├── main.py            # FastAPI application entry point
│   ├── settings.py        # Configuration management
│   ├── telemetry.py       # OpenTelemetry setup
│   ├── middleware/        # Custom middleware
│   ├── common/            # Shared utilities
│   ├── db/               # Database configuration
│   ├── api/              # API versioning
│   └── domain/           # Business domains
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
├── ops/                   # Observability configurations
├── deploy/               # Deployment manifests
├── scripts/              # Utility scripts
└── tests/               # Test suite
```

## Architecture Patterns

### Idempotency
All mutating operations support idempotency keys to prevent duplicate processing.

### Outbox Pattern
Domain events are persisted in an outbox table and published asynchronously.

### RBAC
Role-based access control with support for: `student`, `landlord`, `organiser`, `security_company`, `admin`.

### Observability
- Distributed tracing via OpenTelemetry
- Metrics exposed at `/metrics`
- Health checks at `/healthz` and `/readyz`

## Microservice Extraction

Each domain module is designed for future extraction:
- Separate PostgreSQL schema per module
- Event-driven communication via message broker
- Shared nothing architecture
- Independent deployment capability

See `docs/microservice-extraction.md` for detailed extraction guide.

## Testing

```bash
# Run all tests
make test

# Run with coverage
make test-coverage

# Run integration tests
make test-integration

# Run load tests
make test-load
```

## Contributing

1. Create a feature branch
2. Make changes
3. Run tests and linting
4. Submit a pull request

## License

MIT

