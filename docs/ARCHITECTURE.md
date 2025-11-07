# Students Hub Architecture

## Overview

Students Hub is a FastAPI-based monolithic application designed with microservice-ready architecture following Domain-Driven Design (DDD) principles. The application is built to support student housing, event management, and related services while maintaining clear boundaries for future microservice extraction.

## Architecture Principles

### 1. Domain-Driven Design (DDD)

Each domain module follows DDD principles with:
- **Models**: SQLAlchemy ORM models (database entities)
- **Schemas**: Pydantic models for validation and serialization
- **Repository**: Database access layer
- **Service**: Business logic layer
- **Router**: API endpoints
- **Events**: Domain events for inter-module communication

### 2. Microservice-Ready Boundaries

#### Database Schema Isolation
Each domain has its own PostgreSQL schema:
- `users` - User management
- `properties` - Property listings
- `bookings` - Booking and leases
- `payments` - Payment processing
- `messaging` - Chat and notifications
- `security_reg` - Security registrations
- `events` - Event management
- `ticketing` - Ticket sales
- `orders` - Order processing
- `analytics` - Analytics and reporting

This schema-per-module approach enables:
- Independent database migrations per domain
- Clear data ownership
- Easy extraction to separate databases

#### Event-Driven Communication

Domains communicate through events using the outbox pattern:
1. Business logic produces domain events
2. Events stored in outbox table within same transaction
3. Background worker publishes events to Kafka/RabbitMQ
4. Other domains consume events asynchronously

Example events:
- `UserCreated`, `UserVerified`
- `PropertyPublished`, `PropertyBooked`
- `BookingConfirmed`, `LeaseCreated`
- `PaymentSucceeded`, `PaymentFailed`

### 3. Layered Architecture

```
┌─────────────────────────────────────┐
│         API Layer (FastAPI)         │
│  - Request validation (Pydantic)    │
│  - Response serialization           │
│  - OpenAPI documentation            │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│       Service Layer (Business)      │
│  - Business logic                   │
│  - Orchestration                    │
│  - Event publishing                 │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│      Repository Layer (Data)        │
│  - Database queries                 │
│  - Data persistence                 │
│  - Transaction management           │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│         Infrastructure              │
│  - PostgreSQL (OLTP)               │
│  - Redis (Cache/Locks)             │
│  - MinIO (Object Storage)          │
│  - Kafka (Event Streaming)         │
└─────────────────────────────────────┘
```

## Core Patterns

### 1. Repository Pattern
Encapsulates data access logic:
```python
class UserRepository:
    async def create(self, user: User) -> User: ...
    async def get_by_id(self, user_id: UUID) -> User | None: ...
    async def get_by_email(self, email: str) -> User | None: ...
```

### 2. Service Pattern
Contains business logic:
```python
class UserService:
    async def create_user(self, data: UserCreate) -> User:
        # Validation
        # Business rules
        # Persistence
        # Event publishing
```

### 3. Outbox Pattern
Ensures reliable event publishing:
1. Write business data + outbox event in same transaction
2. Background worker polls outbox
3. Publishes to message broker
4. Marks as processed

### 4. Idempotency
All mutating operations support idempotency:
- Client provides `Idempotency-Key` header
- Server caches response in Redis with TTL
- Duplicate requests return cached response

### 5. Adapter Pattern
External integrations use adapters:
```python
class PaymentProvider(ABC):
    @abstractmethod
    async def create_payment_intent(...): ...

class StripeProvider(PaymentProvider): ...
class PaystackProvider(PaymentProvider): ...
```

## Technology Stack

### Core Framework
- **FastAPI**: Modern async web framework
- **SQLAlchemy 2.0**: Async ORM
- **Pydantic v2**: Data validation
- **Alembic**: Database migrations
- **Uvicorn**: ASGI server

### Data Stores
- **PostgreSQL 16**: Primary database
- **Redis 7**: Cache and distributed locks
- **MinIO**: S3-compatible object storage
- **Elasticsearch**: Search (optional)

### Messaging & Events
- **Kafka**: Event streaming
- **RabbitMQ**: Alternative message broker

### Authentication
- **Keycloak**: OIDC provider
- **JWT**: Token-based auth

### Observability
- **OpenTelemetry**: Distributed tracing
- **Prometheus**: Metrics
- **Grafana**: Visualization
- **Jaeger**: Trace analysis
- **Loki**: Log aggregation

## Security

### Authentication & Authorization
- JWT-based authentication
- Role-based access control (RBAC)
- Supported roles: student, landlord, organiser, security_company, admin

### Data Protection
- Password hashing with bcrypt
- Encrypted sensitive data
- TLS for all communications
- Input validation with Pydantic

### API Security
- Rate limiting per user/IP
- CORS configuration
- Request validation
- SQL injection prevention (ORM)

## Performance Considerations

### Caching Strategy
- User sessions in Redis
- Search results (short TTL)
- Static content via CDN

### Database Optimization
- Connection pooling
- Query optimization with indexes
- Materialized views for analytics
- Read replicas for heavy queries

### Async Everything
- Async database operations
- Async HTTP clients
- Async event processing
- Non-blocking I/O

## Scalability

### Horizontal Scaling
- Stateless application servers
- Load balancer distribution
- Session storage in Redis
- Shared file storage (MinIO)

### Vertical Scaling
- Database connection pooling
- Worker process tuning
- Resource allocation

### Future Microservice Extraction
Each module can be extracted as:
1. Copy domain folder
2. Extract database schema
3. Set up message broker consumers
4. Deploy independently
5. Update API gateway routes

## Development Workflow

### Local Development
```bash
# Start infrastructure
docker-compose up -d postgres redis minio

# Run migrations
alembic upgrade head

# Seed database
python scripts/seed_data.py

# Start application
uvicorn app.main:app --reload
```

### Testing
- Unit tests for business logic
- Integration tests with testcontainers
- Load tests for critical paths
- Contract tests for APIs

### CI/CD Pipeline
1. Lint (ruff, mypy)
2. Unit tests
3. Integration tests
4. Build Docker image
5. Deploy to staging
6. Run smoke tests
7. Deploy to production

## Monitoring & Operations

### Health Checks
- `/healthz` - Application health
- `/readyz` - Readiness (DB, Redis, etc.)
- `/metrics` - Prometheus metrics

### Logging
- Structured logging (JSON)
- Correlation IDs for tracing
- Log levels per environment
- Centralized in Loki

### Alerts
- High error rates
- Response time degradation
- Database connection issues
- Payment failures
- Event processing delays

## Future Considerations

### Microservice Boundaries
Priority order for extraction:
1. **Payments**: External dependencies, compliance
2. **Search**: Resource-intensive, independent scaling
3. **Messaging**: Real-time requirements
4. **Analytics**: Heavy queries, separate concerns

### Multi-tenancy
- Schema-per-tenant
- Row-level security
- Tenant isolation

### International Expansion
- Multi-currency support
- Localization (i18n)
- Regional deployments
- Compliance (GDPR, etc.)

