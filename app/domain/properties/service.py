"""Property service layer"""

import os
from datetime import datetime
from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.storage import get_storage_client
from app.domain.properties.models import (
    Amenity,
    Availability,
    Property,
    PropertyMedia,
    PropertyStatus,
    PropertyType,
)
from app.domain.properties.repo import PropertyRepository
from app.domain.properties.schemas import (
    AmenityCreate,
    AvailabilityCreate,
    AvailabilityUpdate,
    PropertyCreate,
    PropertyMediaUpload,
    PropertyUpdate,
)
from app.settings import get_settings

settings = get_settings()


class PropertyService:
    """Business logic for property operations"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = PropertyRepository(session)
    
    async def create_property(
        self,
        landlord_id: UUID,
        property_data: PropertyCreate,
    ) -> Property:
        """Create a new property"""
        # Create property
        property = Property(
            landlord_id=landlord_id,
            title=property_data.title,
            description=property_data.description,
            property_type=property_data.property_type,
            address=property_data.address,
            city=property_data.city,
            state=property_data.state,
            country=property_data.country,
            postal_code=property_data.postal_code,
            latitude=property_data.latitude,
            longitude=property_data.longitude,
            bedrooms=property_data.bedrooms,
            bathrooms=property_data.bathrooms,
            square_meters=property_data.square_meters,
            floor_number=property_data.floor_number,
            total_floors=property_data.total_floors,
            price_per_month=property_data.price_per_month,
            security_deposit=property_data.security_deposit,
            currency=property_data.currency,
            available_from=property_data.available_from,
            minimum_stay_months=property_data.minimum_stay_months,
            maximum_occupants=property_data.maximum_occupants,
            furnished=property_data.furnished,
            pets_allowed=property_data.pets_allowed,
            smoking_allowed=property_data.smoking_allowed,
            status=PropertyStatus.DRAFT,
        )
        
        property = await self.repo.create(property)
        
        # Add amenities
        for amenity_id in property_data.amenity_ids:
            await self.repo.add_property_amenity(property.id, amenity_id)
        
        # Refresh to load relationships
        property = await self.repo.get_by_id(property.id)
        
        # TODO: Publish PropertyCreated event
        
        return property
    
    async def get_property(self, property_id: UUID) -> Property:
        """Get property by ID"""
        property = await self.repo.get_by_id(property_id)
        if not property:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Property not found",
            )
        return property
    
    async def update_property(
        self,
        property_id: UUID,
        property_data: PropertyUpdate,
        landlord_id: UUID | None = None,
    ) -> Property:
        """Update property"""
        property = await self.get_property(property_id)
        
        # Check ownership
        if landlord_id and property.landlord_id != landlord_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this property",
            )
        
        # Update fields
        if property_data.title is not None:
            property.title = property_data.title
        
        if property_data.description is not None:
            property.description = property_data.description
        
        if property_data.property_type is not None:
            property.property_type = property_data.property_type
        
        if property_data.status is not None:
            property.status = property_data.status
            if property_data.status == PropertyStatus.ACTIVE and not property.published_at:
                property.published_at = datetime.utcnow()
        
        if property_data.address is not None:
            property.address = property_data.address
        
        if property_data.city is not None:
            property.city = property_data.city
        
        if property_data.state is not None:
            property.state = property_data.state
        
        if property_data.bedrooms is not None:
            property.bedrooms = property_data.bedrooms
        
        if property_data.bathrooms is not None:
            property.bathrooms = property_data.bathrooms
        
        if property_data.price_per_month is not None:
            property.price_per_month = property_data.price_per_month
        
        if property_data.security_deposit is not None:
            property.security_deposit = property_data.security_deposit
        
        if property_data.furnished is not None:
            property.furnished = property_data.furnished
        
        if property_data.pets_allowed is not None:
            property.pets_allowed = property_data.pets_allowed
        
        if property_data.smoking_allowed is not None:
            property.smoking_allowed = property_data.smoking_allowed
        
        # Update amenities if provided
        if property_data.amenity_ids is not None:
            # Remove existing amenities
            await self.repo.remove_property_amenities(property_id)
            # Add new amenities
            for amenity_id in property_data.amenity_ids:
                await self.repo.add_property_amenity(property_id, amenity_id)
        
        property = await self.repo.update(property)
        
        # TODO: Publish PropertyUpdated event
        
        return property
    
    async def delete_property(
        self,
        property_id: UUID,
        landlord_id: UUID | None = None,
    ) -> None:
        """Delete property"""
        property = await self.get_property(property_id)
        
        # Check ownership
        if landlord_id and property.landlord_id != landlord_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this property",
            )
        
        deleted = await self.repo.delete(property_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Property not found",
            )
        
        # TODO: Publish PropertyDeleted event
    
    async def list_properties(
        self,
        skip: int = 0,
        limit: int = 100,
        landlord_id: UUID | None = None,
        city: str | None = None,
        property_type: PropertyType | None = None,
        status: PropertyStatus | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        bedrooms: int | None = None,
        furnished: bool | None = None,
    ) -> tuple[list[Property], int]:
        """List properties with filtering"""
        properties = await self.repo.get_all(
            skip=skip,
            limit=limit,
            landlord_id=landlord_id,
            city=city,
            property_type=property_type,
            status=status,
            min_price=min_price,
            max_price=max_price,
            bedrooms=bedrooms,
            furnished=furnished,
        )
        
        total = await self.repo.count(
            landlord_id=landlord_id,
            city=city,
            property_type=property_type,
            status=status,
            min_price=min_price,
            max_price=max_price,
            bedrooms=bedrooms,
            furnished=furnished,
        )
        
        return properties, total
    
    # Amenity operations
    async def create_amenity(self, amenity_data: AmenityCreate) -> Amenity:
        """Create new amenity"""
        # Check if amenity already exists
        existing = await self.repo.get_amenity_by_name(amenity_data.name)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Amenity already exists",
            )
        
        amenity = Amenity(
            name=amenity_data.name,
            icon=amenity_data.icon,
            category=amenity_data.category,
        )
        
        return await self.repo.create_amenity(amenity)
    
    async def list_amenities(self) -> list[Amenity]:
        """List all amenities"""
        return await self.repo.list_amenities()
    
    # Media operations
    async def upload_image(
        self,
        property_id: UUID,
        file: UploadFile,
        metadata: PropertyMediaUpload,
        landlord_id: UUID | None = None,
    ) -> PropertyMedia:
        """Upload property image"""
        property = await self.get_property(property_id)
        
        # Check ownership
        if landlord_id and property.landlord_id != landlord_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to upload images for this property",
            )
        
        # Validate file type
        if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed types: {settings.ALLOWED_IMAGE_TYPES}",
            )
        
        # Validate file size
        content = await file.read()
        file_size = len(content)
        max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        
        if file_size > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE_MB}MB",
            )
        
        # Generate unique filename
        ext = os.path.splitext(file.filename or "image.jpg")[1]
        object_name = f"properties/{property_id}/{UUID(int=0).hex}{ext}"
        
        # Upload to MinIO
        storage = get_storage_client()
        url = await storage.upload_file(content, object_name, file.content_type or "image/jpeg")
        
        # Create media record
        media = PropertyMedia(
            property_id=property_id,
            media_type=metadata.media_type,
            url=url,
            title=metadata.title,
            description=metadata.description,
            display_order=metadata.display_order,
            is_primary=metadata.is_primary,
            file_size=file_size,
            mime_type=file.content_type,
        )
        
        return await self.repo.add_media(media)
    
    async def delete_image(
        self,
        property_id: UUID,
        media_id: UUID,
        landlord_id: UUID | None = None,
    ) -> None:
        """Delete property image"""
        property = await self.get_property(property_id)
        
        # Check ownership
        if landlord_id and property.landlord_id != landlord_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete images for this property",
            )
        
        media = await self.repo.get_media(media_id)
        if not media or media.property_id != property_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Media not found",
            )
        
        # Delete from storage
        # TODO: Extract object name from URL and delete from MinIO
        
        # Delete from database
        await self.repo.delete_media(media_id)
    
    # Availability operations
    async def add_availability(
        self,
        property_id: UUID,
        availability_data: AvailabilityCreate,
    ) -> Availability:
        """Add availability slot"""
        property = await self.get_property(property_id)
        
        availability = Availability(
            property_id=property_id,
            start_date=availability_data.start_date,
            end_date=availability_data.end_date,
            status=availability_data.status,
            notes=availability_data.notes,
        )
        
        return await self.repo.add_availability(availability)
    
    async def update_availability(
        self,
        availability_id: UUID,
        availability_data: AvailabilityUpdate,
    ) -> Availability:
        """Update availability slot"""
        availability = await self.repo.get_availability(availability_id)
        if not availability:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Availability not found",
            )
        
        if availability_data.start_date is not None:
            availability.start_date = availability_data.start_date
        
        if availability_data.end_date is not None:
            availability.end_date = availability_data.end_date
        
        if availability_data.status is not None:
            availability.status = availability_data.status
        
        if availability_data.notes is not None:
            availability.notes = availability_data.notes
        
        return await self.repo.update_availability(availability)

