"""Property API routes"""

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.dto import PaginatedResponse, PaginationParams
from app.db.base import get_db
from app.domain.properties.models import PropertyStatus, PropertyType
from app.domain.properties.schemas import (
    AmenityCreate,
    AmenityResponse,
    AvailabilityCreate,
    AvailabilityResponse,
    AvailabilityUpdate,
    PropertyCreate,
    PropertyMediaResponse,
    PropertyMediaUpload,
    PropertyResponse,
    PropertyUpdate,
)
from app.domain.properties.service import PropertyService

router = APIRouter()


def get_property_service(session: AsyncSession = Depends(get_db)) -> PropertyService:
    """Dependency to get property service"""
    return PropertyService(session)


# Property CRUD operations
@router.post("", response_model=PropertyResponse, status_code=status.HTTP_201_CREATED)
async def create_property(
    property_data: PropertyCreate,
    service: PropertyService = Depends(get_property_service),
    # TODO: Get landlord_id from JWT
) -> PropertyResponse:
    """Create a new property (landlord only)"""
    # TODO: Get landlord_id from authenticated user
    landlord_id = UUID("00000000-0000-0000-0000-000000000000")  # Placeholder
    
    property = await service.create_property(landlord_id, property_data)
    return PropertyResponse.model_validate(property)


@router.get("", response_model=PaginatedResponse[PropertyResponse])
async def list_properties(
    pagination: PaginationParams = Depends(),
    city: str | None = Query(None, description="Filter by city"),
    property_type: PropertyType | None = Query(None, description="Filter by property type"),
    status_filter: PropertyStatus | None = Query(
        PropertyStatus.ACTIVE,
        alias="status",
        description="Filter by status",
    ),
    min_price: float | None = Query(None, ge=0, description="Minimum price per month"),
    max_price: float | None = Query(None, ge=0, description="Maximum price per month"),
    bedrooms: int | None = Query(None, ge=0, le=20, description="Number of bedrooms"),
    furnished: bool | None = Query(None, description="Filter by furnished"),
    service: PropertyService = Depends(get_property_service),
) -> PaginatedResponse[PropertyResponse]:
    """List all properties with filtering"""
    properties, total = await service.list_properties(
        skip=pagination.offset,
        limit=pagination.limit,
        city=city,
        property_type=property_type,
        status=status_filter,
        min_price=min_price,
        max_price=max_price,
        bedrooms=bedrooms,
        furnished=furnished,
    )
    
    return PaginatedResponse.create(
        items=[PropertyResponse.model_validate(prop) for prop in properties],
        total=total,
        pagination=pagination,
    )


@router.get("/{property_id}", response_model=PropertyResponse)
async def get_property(
    property_id: UUID,
    service: PropertyService = Depends(get_property_service),
) -> PropertyResponse:
    """Get property by ID"""
    property = await service.get_property(property_id)
    return PropertyResponse.model_validate(property)


@router.patch("/{property_id}", response_model=PropertyResponse)
async def update_property(
    property_id: UUID,
    property_data: PropertyUpdate,
    service: PropertyService = Depends(get_property_service),
    # TODO: Get landlord_id from JWT and verify ownership
) -> PropertyResponse:
    """Update property (landlord only)"""
    # TODO: Get landlord_id from authenticated user
    landlord_id = None
    
    property = await service.update_property(property_id, property_data, landlord_id)
    return PropertyResponse.model_validate(property)


@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_property(
    property_id: UUID,
    service: PropertyService = Depends(get_property_service),
    # TODO: Get landlord_id from JWT and verify ownership
) -> None:
    """Delete property (landlord only)"""
    # TODO: Get landlord_id from authenticated user
    landlord_id = None
    
    await service.delete_property(property_id, landlord_id)


# Image upload operations
@router.post(
    "/{property_id}/images",
    response_model=PropertyMediaResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_property_image(
    property_id: UUID,
    file: UploadFile = File(...),
    title: str | None = Form(None),
    description: str | None = Form(None),
    display_order: int = Form(0),
    is_primary: bool = Form(False),
    service: PropertyService = Depends(get_property_service),
    # TODO: Get landlord_id from JWT and verify ownership
) -> PropertyMediaResponse:
    """Upload property image (landlord only)"""
    # TODO: Get landlord_id from authenticated user
    landlord_id = None
    
    metadata = PropertyMediaUpload(
        title=title,
        description=description,
        display_order=display_order,
        is_primary=is_primary,
    )
    
    media = await service.upload_image(property_id, file, metadata, landlord_id)
    return PropertyMediaResponse.model_validate(media)


@router.delete(
    "/{property_id}/images/{media_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_property_image(
    property_id: UUID,
    media_id: UUID,
    service: PropertyService = Depends(get_property_service),
    # TODO: Get landlord_id from JWT and verify ownership
) -> None:
    """Delete property image (landlord only)"""
    # TODO: Get landlord_id from authenticated user
    landlord_id = None
    
    await service.delete_image(property_id, media_id, landlord_id)


# Landlord's properties
@router.get("/landlords/{landlord_id}/properties", response_model=PaginatedResponse[PropertyResponse])
async def list_landlord_properties(
    landlord_id: UUID,
    pagination: PaginationParams = Depends(),
    status_filter: PropertyStatus | None = Query(None, alias="status"),
    service: PropertyService = Depends(get_property_service),
) -> PaginatedResponse[PropertyResponse]:
    """List properties for a specific landlord"""
    properties, total = await service.list_properties(
        skip=pagination.offset,
        limit=pagination.limit,
        landlord_id=landlord_id,
        status=status_filter,
    )
    
    return PaginatedResponse.create(
        items=[PropertyResponse.model_validate(prop) for prop in properties],
        total=total,
        pagination=pagination,
    )


# Amenities
@router.post("/amenities", response_model=AmenityResponse, status_code=status.HTTP_201_CREATED)
async def create_amenity(
    amenity_data: AmenityCreate,
    service: PropertyService = Depends(get_property_service),
    # TODO: Require admin role
) -> AmenityResponse:
    """Create new amenity (admin only)"""
    amenity = await service.create_amenity(amenity_data)
    return AmenityResponse.model_validate(amenity)


@router.get("/amenities", response_model=list[AmenityResponse])
async def list_amenities(
    service: PropertyService = Depends(get_property_service),
) -> list[AmenityResponse]:
    """List all amenities"""
    amenities = await service.list_amenities()
    return [AmenityResponse.model_validate(amenity) for amenity in amenities]


# Availability
@router.post(
    "/{property_id}/availability",
    response_model=AvailabilityResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_availability(
    property_id: UUID,
    availability_data: AvailabilityCreate,
    service: PropertyService = Depends(get_property_service),
    # TODO: Get landlord_id from JWT and verify ownership
) -> AvailabilityResponse:
    """Add availability slot (landlord only)"""
    availability = await service.add_availability(property_id, availability_data)
    return AvailabilityResponse.model_validate(availability)


@router.patch("/availability/{availability_id}", response_model=AvailabilityResponse)
async def update_availability(
    availability_id: UUID,
    availability_data: AvailabilityUpdate,
    service: PropertyService = Depends(get_property_service),
    # TODO: Get landlord_id from JWT and verify ownership
) -> AvailabilityResponse:
    """Update availability slot (landlord only)"""
    availability = await service.update_availability(availability_id, availability_data)
    return AvailabilityResponse.model_validate(availability)

