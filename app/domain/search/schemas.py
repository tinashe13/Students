"""Search domain schemas"""

from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.properties.models import PropertyType


class PropertySearchQuery(BaseModel):
    """Search query parameters for properties"""
    query: str | None = Field(None, description="Search query text")
    
    # Location filters
    city: str | None = None
    state: str | None = None
    
    # Property filters
    property_type: PropertyType | None = None
    bedrooms: int | None = Field(None, ge=0, le=20)
    bathrooms: int | None = Field(None, ge=0, le=20)
    
    # Price filters
    min_price: Decimal | None = Field(None, ge=0)
    max_price: Decimal | None = Field(None, ge=0)
    
    # Feature filters
    furnished: bool | None = None
    pets_allowed: bool | None = None
    smoking_allowed: bool | None = None
    
    # Pagination
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)
    
    # Sorting
    sort_by: str = Field("relevance", description="Sort by: relevance, price_asc, price_desc, newest")


class PropertySearchResult(BaseModel):
    """Property search result"""
    id: UUID
    title: str
    description: str
    property_type: PropertyType
    city: str
    state: str
    address: str
    bedrooms: int
    bathrooms: int
    price_per_month: Decimal
    currency: str
    furnished: bool
    pets_allowed: bool
    smoking_allowed: bool
    primary_image_url: str | None
    relevance_score: float | None = None
    
    model_config = {"from_attributes": True}


class PropertySearchResponse(BaseModel):
    """Search response with results and metadata"""
    query: str | None
    results: list[PropertySearchResult]
    total: int
    page: int
    page_size: int
    pages: int
    took_ms: float

