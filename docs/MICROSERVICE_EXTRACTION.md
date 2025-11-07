# Microservice Extraction Guide

## Overview

This document outlines the process for extracting modules from the Students Hub monolith into independent microservices. The application is designed to support gradual extraction with minimal disruption.

## Why Extract?

Consider extraction when:
- Module has distinct scalability requirements
- Team wants independent deployment
- Technology stack differs significantly
- Compliance requires isolation
- Performance bottlenecks are localized

## Pre-Extraction Checklist

### 1. Module Readiness
- [ ] Clear domain boundaries
- [ ] Minimal coupling with other modules
- [ ] Event-driven communication in place
- [ ] Separate database schema
- [ ] Comprehensive test coverage

### 2. Infrastructure Readiness
- [ ] Message broker operational (Kafka/RabbitMQ)
- [ ] API gateway configured
- [ ] Monitoring and tracing set up
- [ ] CI/CD pipelines ready
- [ ] Database backup strategy

### 3. Team Readiness
- [ ] Team understands microservice patterns
- [ ] On-call rotation established
- [ ] Incident response procedures
- [ ] Documentation complete

## Extraction Process

### Step 1: Analyze Dependencies

Identify all dependencies:
```bash
# Find database dependencies
grep -r "from app.domain.{module}" app/

# Find event dependencies  
grep -r "{Module}Event" app/

# Find API dependencies
grep -r "/api/v1/{module}" app/
```

### Step 2: Implement Async Communication

Replace synchronous calls with events:

**Before (Synchronous)**:
```python
# In bookings service
property_service = PropertyService(session)
property = await property_service.get_property(property_id)
```

**After (Asynchronous)**:
```python
# In bookings service
# Request property data via event
await publisher.publish(PropertyDataRequested(property_id))

# Listen for response
@event_handler("property.data.response")
async def handle_property_data(event: PropertyDataResponse):
    # Cache or use property data
```

### Step 3: Separate Database

#### 3.1 Extract Schema
```sql
-- Create new database for microservice
CREATE DATABASE students_hub_{module};

-- Export schema
pg_dump -U students_hub -n {module} students_hub > {module}_schema.sql

-- Import to new database
psql -U students_hub students_hub_{module} < {module}_schema.sql
```

#### 3.2 Data Migration
```python
# Migration script
async def migrate_data():
    # Read from monolith DB
    old_data = await old_db.execute(select_query)
    
    # Write to new DB
    for record in old_data:
        await new_db.execute(insert_query, record)
```

#### 3.3 Dual-Write Period
During migration:
1. Write to both databases
2. Compare results
3. Fix discrepancies
4. Cut over to new database
5. Remove old schema

### Step 4: Create Microservice Codebase

#### 4.1 Copy Module
```bash
# Create new repository
mkdir students-hub-{module}-service
cd students-hub-{module}-service

# Copy domain module
cp -r ../students-hub/app/domain/{module}/* ./app/

# Copy shared utilities
cp -r ../students-hub/app/common ./app/
```

#### 4.2 Update Dependencies
```toml
# pyproject.toml
[project]
name = "students-hub-{module}-service"
dependencies = [
    "fastapi",
    "sqlalchemy[asyncio]",
    # ... minimal dependencies
]
```

#### 4.3 Configure Database
```python
# settings.py
DATABASE_URL = "postgresql+asyncpg://user:pass@host/{module}_db"
```

#### 4.4 Set Up Event Consumers
```python
# consumers.py
@kafka_consumer("users.created")
async def handle_user_created(event: UserCreatedEvent):
    # Replicate user data locally if needed
    pass

@kafka_consumer("bookings.confirmed")  
async def handle_booking_confirmed(event: BookingConfirmedEvent):
    # Process in this service
    pass
```

### Step 5: Update Monolith

#### 5.1 Add HTTP Client
```python
# In monolith
class {Module}Client:
    def __init__(self):
        self.base_url = settings.{MODULE}_SERVICE_URL
        
    async def get_{resource}(self, id: UUID):
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/api/v1/{resource}/{id}")
            return response.json()
```

#### 5.2 Feature Flag
```python
# settings.py
USE_{MODULE}_SERVICE = env.bool("USE_{MODULE}_SERVICE", False)

# In service
if settings.USE_{MODULE}_SERVICE:
    return await {module}_client.get_{resource}(id)
else:
    return await local_repo.get_{resource}(id)
```

### Step 6: Deploy & Test

#### 6.1 Deploy Microservice
```bash
# Deploy to staging
kubectl apply -f deploy/k8s/{module}-service.yaml

# Verify health
curl https://{module}-service.staging/healthz
```

#### 6.2 Integration Testing
```python
# Test end-to-end flows
async def test_booking_with_extracted_payments():
    # Create booking in monolith
    booking = await create_booking()
    
    # Process payment in microservice
    payment = await process_payment(booking.id)
    
    # Verify booking confirmed in monolith
    assert booking.status == BookingStatus.CONFIRMED
```

#### 6.3 Load Testing
```bash
# Test with realistic load
locust -f tests/load/microservice_load.py --host https://staging
```

### Step 7: Gradual Rollout

#### 7.1 Canary Deployment
```yaml
# Route 10% of traffic to microservice
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
spec:
  http:
  - match:
    - headers:
        cookie:
          regex: ".*canary=true.*"
    route:
    - destination:
        host: {module}-service
  - route:
    - destination:
        host: monolith
      weight: 90
    - destination:
        host: {module}-service
      weight: 10
```

#### 7.2 Monitor Metrics
- Error rates
- Latency (p50, p95, p99)
- Request volume
- Event processing lag

#### 7.3 Increase Traffic
Gradually increase to 25% → 50% → 75% → 100%

### Step 8: Remove from Monolith

#### 8.1 Delete Code
```bash
# After 100% traffic to microservice
rm -rf app/domain/{module}
```

#### 8.2 Database Cleanup
```sql
-- Drop schema from monolith DB
DROP SCHEMA {module} CASCADE;
```

#### 8.3 Update Documentation
- Architecture diagrams
- API documentation
- Runbooks

## Example: Payments Microservice Extraction

### Phase 1: Preparation (Week 1-2)

```python
# 1. Ensure all payment operations publish events
class PaymentService:
    async def process_payment(self, data):
        payment = await self.repo.create(data)
        
        # Publish event
        await self.publisher.publish(
            PaymentProcessedEvent(
                payment_id=payment.id,
                booking_id=payment.booking_id,
                amount=payment.amount,
            )
        )
```

### Phase 2: Extract (Week 3-4)

```bash
# Create new service
mkdir students-hub-payments-service
cp -r app/domain/payments/* students-hub-payments-service/app/

# Extract database schema
pg_dump -n payments students_hub > payments_schema.sql
createdb students_hub_payments
psql students_hub_payments < payments_schema.sql
```

### Phase 3: Deploy (Week 5)

```yaml
# k8s deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: payments-service
spec:
  replicas: 3
  template:
    spec:
      containers:
      - name: payments-service
        image: students-hub/payments-service:v1.0
        env:
        - name: DATABASE_URL
          value: postgresql://payments_db
```

### Phase 4: Migration (Week 6-8)

```python
# In monolith - add feature flag
if settings.USE_PAYMENTS_SERVICE:
    payment = await payments_client.create_payment(data)
else:
    payment = await payments_service.create_payment(data)
```

### Phase 5: Cleanup (Week 9)

```bash
# Remove from monolith
rm -rf app/domain/payments
DROP SCHEMA payments CASCADE;
```

## Module Extraction Priority

### Priority 1: Payments
**Reasoning**: External dependencies, PCI compliance, independent scaling

**Complexity**: Medium
- Clear boundaries
- Well-defined events
- Limited dependencies

**Estimated Effort**: 6-8 weeks

### Priority 2: Search  
**Reasoning**: Resource-intensive, different scaling needs

**Complexity**: Low
- Mostly read-only
- Independent data store
- No transaction requirements

**Estimated Effort**: 4-6 weeks

### Priority 3: Messaging
**Reasoning**: Real-time requirements, WebSocket handling

**Complexity**: High
- Stateful connections
- Presence management
- Notification delivery

**Estimated Effort**: 8-12 weeks

### Priority 4: Analytics
**Reasoning**: Heavy queries, separate concerns

**Complexity**: Low
- Read-only replica
- Time-series data
- Batch processing

**Estimated Effort**: 4-6 weeks

## Common Pitfalls

### 1. Distributed Transactions
**Problem**: Need to update multiple services atomically

**Solution**: Use saga pattern or eventual consistency

### 2. Data Duplication
**Problem**: Same data needed in multiple services

**Solution**: 
- Event-driven replication
- Caching with TTL
- Accept eventual consistency

### 3. Network Failures
**Problem**: Service-to-service calls can fail

**Solution**:
- Implement retries with exponential backoff
- Circuit breakers
- Fallback strategies

### 4. Testing Complexity
**Problem**: End-to-end tests span multiple services

**Solution**:
- Contract testing
- Service virtualization
- Testcontainers

## Rollback Plan

If extraction fails:

1. **Route traffic back to monolith**
   ```yaml
   # Update traffic split to 0%
   weight: 0
   ```

2. **Re-enable dual-write**
   ```python
   # Temporarily write to both
   await monolith_repo.create(data)
   await microservice_client.create(data)
   ```

3. **Sync data back**
   ```python
   # Copy any new data from microservice to monolith
   await sync_data_to_monolith()
   ```

4. **Post-mortem**
   - Document what went wrong
   - Plan corrective actions
   - Re-attempt with fixes

## Success Criteria

- [ ] Zero downtime during migration
- [ ] No data loss
- [ ] Error rate < baseline
- [ ] p95 latency < baseline
- [ ] All tests passing
- [ ] Team can deploy independently
- [ ] Monitoring and alerting working
- [ ] Documentation updated

## Conclusion

Microservice extraction is a gradual process requiring careful planning and execution. The Students Hub architecture is designed to support this evolution while maintaining system stability and team productivity.

