"""User domain events"""

from datetime import datetime
from uuid import UUID

from app.common.events import DomainEvent
from app.domain.users.models import UserRole, UserStatus


class UserCreatedEvent(DomainEvent):
    """Event published when a user is created"""
    
    def __init__(
        self,
        user_id: UUID,
        email: str,
        role: UserRole,
        created_at: datetime,
    ):
        super().__init__(
            event_type="user.created",
            aggregate_id=user_id,
            aggregate_type="user",
            data={
                "email": email,
                "role": role.value,
                "created_at": created_at.isoformat(),
            },
        )


class UserUpdatedEvent(DomainEvent):
    """Event published when a user is updated"""
    
    def __init__(
        self,
        user_id: UUID,
        updated_fields: dict,
        updated_at: datetime,
    ):
        super().__init__(
            event_type="user.updated",
            aggregate_id=user_id,
            aggregate_type="user",
            data={
                "updated_fields": updated_fields,
                "updated_at": updated_at.isoformat(),
            },
        )


class UserDeletedEvent(DomainEvent):
    """Event published when a user is deleted"""
    
    def __init__(
        self,
        user_id: UUID,
        email: str,
        deleted_at: datetime,
    ):
        super().__init__(
            event_type="user.deleted",
            aggregate_id=user_id,
            aggregate_type="user",
            data={
                "email": email,
                "deleted_at": deleted_at.isoformat(),
            },
        )


class UserStatusChangedEvent(DomainEvent):
    """Event published when a user's status changes"""
    
    def __init__(
        self,
        user_id: UUID,
        old_status: UserStatus,
        new_status: UserStatus,
        changed_at: datetime,
    ):
        super().__init__(
            event_type="user.status_changed",
            aggregate_id=user_id,
            aggregate_type="user",
            data={
                "old_status": old_status.value,
                "new_status": new_status.value,
                "changed_at": changed_at.isoformat(),
            },
        )


class UserVerifiedEvent(DomainEvent):
    """Event published when a user is verified"""
    
    def __init__(
        self,
        user_id: UUID,
        email: str,
        verified_at: datetime,
    ):
        super().__init__(
            event_type="user.verified",
            aggregate_id=user_id,
            aggregate_type="user",
            data={
                "email": email,
                "verified_at": verified_at.isoformat(),
            },
        )

