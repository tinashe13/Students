"""Property domain events"""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.common.events import DomainEvent
from app.domain.properties.models import PropertyStatus, PropertyType


class PropertyCreatedEvent(DomainEvent):
    """Event published when a property is created"""
    
    def __init__(
        self,
        property_id: UUID,
        landlord_id: UUID,
        title: str,
        property_type: PropertyType,
        city: str,
        price_per_month: Decimal,
        created_at: datetime,
    ):
        super().__init__(
            event_type="property.created",
            aggregate_id=property_id,
            aggregate_type="property",
            data={
                "landlord_id": str(landlord_id),
                "title": title,
                "property_type": property_type.value,
                "city": city,
                "price_per_month": str(price_per_month),
                "created_at": created_at.isoformat(),
            },
        )


class PropertyUpdatedEvent(DomainEvent):
    """Event published when a property is updated"""
    
    def __init__(
        self,
        property_id: UUID,
        updated_fields: dict,
        updated_at: datetime,
    ):
        super().__init__(
            event_type="property.updated",
            aggregate_id=property_id,
            aggregate_type="property",
            data={
                "updated_fields": updated_fields,
                "updated_at": updated_at.isoformat(),
            },
        )


class PropertyDeletedEvent(DomainEvent):
    """Event published when a property is deleted"""
    
    def __init__(
        self,
        property_id: UUID,
        landlord_id: UUID,
        deleted_at: datetime,
    ):
        super().__init__(
            event_type="property.deleted",
            aggregate_id=property_id,
            aggregate_type="property",
            data={
                "landlord_id": str(landlord_id),
                "deleted_at": deleted_at.isoformat(),
            },
        )


class PropertyPublishedEvent(DomainEvent):
    """Event published when a property is published/activated"""
    
    def __init__(
        self,
        property_id: UUID,
        landlord_id: UUID,
        published_at: datetime,
    ):
        super().__init__(
            event_type="property.published",
            aggregate_id=property_id,
            aggregate_type="property",
            data={
                "landlord_id": str(landlord_id),
                "published_at": published_at.isoformat(),
            },
        )


class PropertyStatusChangedEvent(DomainEvent):
    """Event published when a property's status changes"""
    
    def __init__(
        self,
        property_id: UUID,
        old_status: PropertyStatus,
        new_status: PropertyStatus,
        changed_at: datetime,
    ):
        super().__init__(
            event_type="property.status_changed",
            aggregate_id=property_id,
            aggregate_type="property",
            data={
                "old_status": old_status.value,
                "new_status": new_status.value,
                "changed_at": changed_at.isoformat(),
            },
        )

