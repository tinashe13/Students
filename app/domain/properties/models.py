"""Property domain models"""

from datetime import datetime
from decimal import Decimal
from enum import Enum as PyEnum
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class PropertyType(str, PyEnum):
    """Types of properties"""
    APARTMENT = "APARTMENT"
    HOUSE = "HOUSE"
    STUDIO = "STUDIO"
    SHARED_ROOM = "SHARED_ROOM"
    STUDENT_HALL = "STUDENT_HALL"
    HOSTEL = "HOSTEL"


class PropertyStatus(str, PyEnum):
    """Property listing status"""
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    RENTED = "RENTED"
    MAINTENANCE = "MAINTENANCE"


class Property(Base):
    """Property model"""
    __tablename__ = "properties"
    __table_args__ = {"schema": "properties"}
    
    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        index=True,
    )
    
    # Landlord (owner)
    landlord_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        nullable=False,
        index=True,
    )
    
    # Basic information
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    property_type: Mapped[PropertyType] = mapped_column(
        Enum(PropertyType, name="property_type", schema="properties"),
        nullable=False,
    )
    status: Mapped[PropertyStatus] = mapped_column(
        Enum(PropertyStatus, name="property_status", schema="properties"),
        nullable=False,
        default=PropertyStatus.DRAFT,
    )
    
    # Location
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False, default="Nigeria")
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    
    # Geolocation
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 8), nullable=True)
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(11, 8), nullable=True)
    
    # Property details
    bedrooms: Mapped[int] = mapped_column(Integer, nullable=False)
    bathrooms: Mapped[int] = mapped_column(Integer, nullable=False)
    square_meters: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    floor_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_floors: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Pricing
    price_per_month: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    security_deposit: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="NGN")
    
    # Availability
    available_from: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    minimum_stay_months: Mapped[int] = mapped_column(Integer, nullable=False, default=6)
    maximum_occupants: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    
    # Features
    furnished: Mapped[bool] = mapped_column(Boolean, default=False)
    pets_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    smoking_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    
    # Relationships
    amenities: Mapped[list["PropertyAmenity"]] = relationship(
        back_populates="property",
        cascade="all, delete-orphan",
    )
    availability_slots: Mapped[list["Availability"]] = relationship(
        back_populates="property",
        cascade="all, delete-orphan",
    )
    media: Mapped[list["PropertyMedia"]] = relationship(
        back_populates="property",
        cascade="all, delete-orphan",
    )
    
    def __repr__(self) -> str:
        return f"<Property {self.title} ({self.city})>"


class Amenity(Base):
    """Amenity master data"""
    __tablename__ = "amenities"
    __table_args__ = {"schema": "properties"}
    
    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    icon: Mapped[str | None] = mapped_column(String(50), nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, default="general")
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    
    def __repr__(self) -> str:
        return f"<Amenity {self.name}>"


class PropertyAmenity(Base):
    """Join table for properties and amenities"""
    __tablename__ = "property_amenities"
    __table_args__ = {"schema": "properties"}
    
    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    property_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("properties.properties.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    amenity_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("properties.amenities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Relationships
    property: Mapped["Property"] = relationship(back_populates="amenities")
    amenity: Mapped["Amenity"] = relationship()
    
    def __repr__(self) -> str:
        return f"<PropertyAmenity property={self.property_id} amenity={self.amenity_id}>"


class AvailabilityStatus(str, PyEnum):
    """Availability slot status"""
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    BOOKED = "BOOKED"
    BLOCKED = "BLOCKED"


class Availability(Base):
    """Property availability slots"""
    __tablename__ = "availability"
    __table_args__ = {"schema": "properties"}
    
    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    property_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("properties.properties.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    status: Mapped[AvailabilityStatus] = mapped_column(
        Enum(AvailabilityStatus, name="availability_status", schema="properties"),
        nullable=False,
        default=AvailabilityStatus.AVAILABLE,
    )
    
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    
    # Relationships
    property: Mapped["Property"] = relationship(back_populates="availability_slots")
    
    def __repr__(self) -> str:
        return f"<Availability property={self.property_id} {self.status}>"


class MediaType(str, PyEnum):
    """Media file types"""
    IMAGE = "IMAGE"
    VIDEO = "VIDEO"
    VIRTUAL_TOUR = "VIRTUAL_TOUR"


class PropertyMedia(Base):
    """Property media files (images, videos)"""
    __tablename__ = "media"
    __table_args__ = {"schema": "properties"}
    
    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    property_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("properties.properties.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    media_type: Mapped[MediaType] = mapped_column(
        Enum(MediaType, name="media_type", schema="properties"),
        nullable=False,
    )
    url: Mapped[str] = mapped_column(Text, nullable=False)
    thumbnail_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    
    file_size: Mapped[int | None] = mapped_column(Integer, nullable=True)  # in bytes
    mime_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    
    # Relationships
    property: Mapped["Property"] = relationship(back_populates="media")
    
    def __repr__(self) -> str:
        return f"<PropertyMedia {self.media_type} for property={self.property_id}>"

