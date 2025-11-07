"""Domain events and event publishing"""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class DomainEvent(BaseModel):
    """Base class for domain events"""
    event_id: UUID = Field(default_factory=uuid4)
    event_type: str
    aggregate_id: UUID
    aggregate_type: str
    occurred_at: datetime = Field(default_factory=datetime.utcnow)
    version: int = 1
    data: dict[str, Any]
    metadata: dict[str, Any] = Field(default_factory=dict)


class EventPublisher:
    """Publisher for domain events"""
    
    async def publish(self, event: DomainEvent) -> None:
        """Publish domain event to message broker"""
        # TODO: Implement Kafka publishing
        # TODO: Use outbox pattern for reliability
        pass
    
    async def publish_batch(self, events: list[DomainEvent]) -> None:
        """Publish multiple events in a batch"""
        # TODO: Implement batch publishing
        pass


class OutboxEvent(BaseModel):
    """Outbox pattern event for reliable event publishing"""
    id: UUID = Field(default_factory=uuid4)
    event_type: str
    aggregate_id: UUID
    aggregate_type: str
    payload: dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: datetime | None = None
    retry_count: int = 0
    max_retries: int = 3
    error_message: str | None = None

