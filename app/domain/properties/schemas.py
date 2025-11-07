"""Property domain schemas"""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.domain.properties.models import (
    AvailabilityStatus,
    MediaType,
    PropertyStatus,
    PropertyType,
)


class AmenityBase(BaseModel):
    """Base amenity schema"""
    name: str = Field(..., min_length=1, max_length=100)
    icon: str | None = None
    category: str = "general"


class AmenityCreate(AmenityBase):
    """Schema for creating an amenity"""
    pass


class AmenityResponse(AmenityBase):
    """Schema for amenity response"""
    id: UUID
    created_at: datetime
    
    model_config = {"from_attributes": True}


class PropertyBase(BaseModel):
    """Base property schema"""
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=10)
    property_type: PropertyType
    
    # Location
    address: str = Field(..., min_length=1, max_length=500)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=1, max_length=100)
    country: str = "Nigeria"
    postal_code: str | None = None
    
    # Geolocation
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    
    # Property details
    bedrooms: int = Field(..., ge=0, le=20)
    bathrooms: int = Field(..., ge=0, le=20)
    square_meters: Decimal | None = Field(None, ge=0)
    floor_number: int | None = Field(None, ge=0)
    total_floors: int | None = Field(None, ge=1)
    
    # Pricing
    price_per_month: Decimal = Field(..., ge=0)
    security_deposit: Decimal = Field(..., ge=0)
    currency: str = "NGN"
    
    # Availability
    available_from: datetime | None = None
    minimum_stay_months: int = Field(6, ge=1, le=24)
    maximum_occupants: int = Field(1, ge=1, le=10)
    
    # Features
    furnished: bool = False
    pets_allowed: bool = False
    smoking_allowed: bool = False


class PropertyCreate(PropertyBase):
    """Schema for creating a property"""
    amenity_ids: list[UUID] = Field(default_factory=list)
    
    @field_validator("security_deposit")
    @classmethod
    def validate_deposit(cls, v: Decimal, info) -> Decimal:
        """Validate security deposit is reasonable"""
        if hasattr(info.data, "price_per_month") and info.data.get("price_per_month"):
            price = info.data.get("price_per_month", Decimal(0))
            if v > price * 3:
                raise ValueError("Security deposit cannot exceed 3 months rent")
        return v


class PropertyUpdate(BaseModel):
    """Schema for updating a property"""
    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, min_length=10)
    property_type: PropertyType | None = None
    status: PropertyStatus | None = None
    
    address: str | None = Field(None, min_length=1, max_length=500)
    city: str | None = Field(None, min_length=1, max_length=100)
    state: str | None = Field(None, min_length=1, max_length=100)
    country: str | None = None
    postal_code: str | None = None
    
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    
    bedrooms: int | None = Field(None, ge=0, le=20)
    bathrooms: int | None = Field(None, ge=0, le=20)
    square_meters: Decimal | None = Field(None, ge=0)
    floor_number: int | None = Field(None, ge=0)
    total_floors: int | None = Field(None, ge=1)
    
    price_per_month: Decimal | None = Field(None, ge=0)
    security_deposit: Decimal | None = Field(None, ge=0)
    currency: str | None = None
    
    available_from: datetime | None = None
    minimum_stay_months: int | None = Field(None, ge=1, le=24)
    maximum_occupants: int | None = Field(None, ge=1, le=10)
    
    furnished: bool | None = None
    pets_allowed: bool | None = None
    smoking_allowed: bool | None = None
    
    amenity_ids: list[UUID] | None = None


class PropertyResponse(PropertyBase):
    """Schema for property response"""
    id: UUID
    landlord_id: UUID
    status: PropertyStatus
    created_at: datetime
    updated_at: datetime
    published_at: datetime | None
    
    amenities: list[AmenityResponse] = Field(default_factory=list)
    
    model_config = {"from_attributes": True}


class PropertyListItem(BaseModel):
    """Schema for property in list view"""
    id: UUID
    title: str
    property_type: PropertyType
    status: PropertyStatus
    city: str
    state: str
    bedrooms: int
    bathrooms: int
    price_per_month: Decimal
    currency: str
    furnished: bool
    primary_image_url: str | None = None
    created_at: datetime
    
    model_config = {"from_attributes": True}


class AvailabilityBase(BaseModel):
    """Base availability schema"""
    start_date: datetime
    end_date: datetime | None = None
    status: AvailabilityStatus = AvailabilityStatus.AVAILABLE
    notes: str | None = None


class AvailabilityCreate(AvailabilityBase):
    """Schema for creating availability"""
    pass


class AvailabilityUpdate(BaseModel):
    """Schema for updating availability"""
    start_date: datetime | None = None
    end_date: datetime | None = None
    status: AvailabilityStatus | None = None
    notes: str | None = None


class AvailabilityResponse(AvailabilityBase):
    """Schema for availability response"""
    id: UUID
    property_id: UUID
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class PropertyMediaBase(BaseModel):
    """Base property media schema"""
    media_type: MediaType
    title: str | None = None
    description: str | None = None
    display_order: int = 0
    is_primary: bool = False


class PropertyMediaCreate(PropertyMediaBase):
    """Schema for creating property media"""
    pass  # URL will be set after upload


class PropertyMediaResponse(PropertyMediaBase):
    """Schema for property media response"""
    id: UUID
    property_id: UUID
    url: str
    thumbnail_url: str | None
    file_size: int | None
    mime_type: str | None
    created_at: datetime
    
    model_config = {"from_attributes": True}


class PropertyMediaUpload(BaseModel):
    """Schema for media upload metadata"""
    media_type: MediaType = MediaType.IMAGE
    title: str | None = None
    description: str | None = None
    display_order: int = 0
    is_primary: bool = False

