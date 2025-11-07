"""Property repository for database operations"""

from uuid import UUID

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.properties.models import (
    Amenity,
    Availability,
    Property,
    PropertyAmenity,
    PropertyMedia,
    PropertyStatus,
    PropertyType,
)


class PropertyRepository:
    """Repository for Property database operations"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, property: Property) -> Property:
        """Create a new property"""
        self.session.add(property)
        await self.session.flush()
        await self.session.refresh(property)
        return property
    
    async def get_by_id(self, property_id: UUID) -> Property | None:
        """Get property by ID with all relationships"""
        result = await self.session.execute(
            select(Property)
            .where(Property.id == property_id)
            .options(
                selectinload(Property.amenities).selectinload(PropertyAmenity.amenity),
                selectinload(Property.media),
                selectinload(Property.availability_slots),
            )
        )
        return result.scalar_one_or_none()
    
    async def get_all(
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
    ) -> list[Property]:
        """Get all properties with filtering"""
        query = select(Property).options(
            selectinload(Property.media),
        )
        
        # Apply filters
        conditions = []
        
        if landlord_id:
            conditions.append(Property.landlord_id == landlord_id)
        
        if city:
            conditions.append(Property.city.ilike(f"%{city}%"))
        
        if property_type:
            conditions.append(Property.property_type == property_type)
        
        if status:
            conditions.append(Property.status == status)
        
        if min_price is not None:
            conditions.append(Property.price_per_month >= min_price)
        
        if max_price is not None:
            conditions.append(Property.price_per_month <= max_price)
        
        if bedrooms is not None:
            conditions.append(Property.bedrooms == bedrooms)
        
        if furnished is not None:
            conditions.append(Property.furnished == furnished)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.order_by(Property.created_at.desc()).offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def count(
        self,
        landlord_id: UUID | None = None,
        city: str | None = None,
        property_type: PropertyType | None = None,
        status: PropertyStatus | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        bedrooms: int | None = None,
        furnished: bool | None = None,
    ) -> int:
        """Count properties with filtering"""
        query = select(func.count(Property.id))
        
        conditions = []
        
        if landlord_id:
            conditions.append(Property.landlord_id == landlord_id)
        
        if city:
            conditions.append(Property.city.ilike(f"%{city}%"))
        
        if property_type:
            conditions.append(Property.property_type == property_type)
        
        if status:
            conditions.append(Property.status == status)
        
        if min_price is not None:
            conditions.append(Property.price_per_month >= min_price)
        
        if max_price is not None:
            conditions.append(Property.price_per_month <= max_price)
        
        if bedrooms is not None:
            conditions.append(Property.bedrooms == bedrooms)
        
        if furnished is not None:
            conditions.append(Property.furnished == furnished)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        result = await self.session.execute(query)
        return result.scalar_one()
    
    async def update(self, property: Property) -> Property:
        """Update property"""
        await self.session.flush()
        await self.session.refresh(property)
        return property
    
    async def delete(self, property_id: UUID) -> bool:
        """Delete property"""
        property = await self.get_by_id(property_id)
        if property:
            await self.session.delete(property)
            await self.session.flush()
            return True
        return False
    
    # Amenity operations
    async def get_amenity(self, amenity_id: UUID) -> Amenity | None:
        """Get amenity by ID"""
        result = await self.session.execute(
            select(Amenity).where(Amenity.id == amenity_id)
        )
        return result.scalar_one_or_none()
    
    async def get_amenity_by_name(self, name: str) -> Amenity | None:
        """Get amenity by name"""
        result = await self.session.execute(
            select(Amenity).where(Amenity.name == name)
        )
        return result.scalar_one_or_none()
    
    async def list_amenities(self) -> list[Amenity]:
        """List all amenities"""
        result = await self.session.execute(select(Amenity).order_by(Amenity.name))
        return list(result.scalars().all())
    
    async def create_amenity(self, amenity: Amenity) -> Amenity:
        """Create new amenity"""
        self.session.add(amenity)
        await self.session.flush()
        await self.session.refresh(amenity)
        return amenity
    
    async def add_property_amenity(
        self,
        property_id: UUID,
        amenity_id: UUID,
    ) -> PropertyAmenity:
        """Add amenity to property"""
        property_amenity = PropertyAmenity(
            property_id=property_id,
            amenity_id=amenity_id,
        )
        self.session.add(property_amenity)
        await self.session.flush()
        await self.session.refresh(property_amenity)
        return property_amenity
    
    async def remove_property_amenities(self, property_id: UUID) -> None:
        """Remove all amenities from property"""
        await self.session.execute(
            select(PropertyAmenity).where(PropertyAmenity.property_id == property_id)
        )
        # SQLAlchemy will handle deletion via cascade
    
    # Media operations
    async def add_media(self, media: PropertyMedia) -> PropertyMedia:
        """Add media to property"""
        self.session.add(media)
        await self.session.flush()
        await self.session.refresh(media)
        return media
    
    async def get_media(self, media_id: UUID) -> PropertyMedia | None:
        """Get media by ID"""
        result = await self.session.execute(
            select(PropertyMedia).where(PropertyMedia.id == media_id)
        )
        return result.scalar_one_or_none()
    
    async def delete_media(self, media_id: UUID) -> bool:
        """Delete media"""
        media = await self.get_media(media_id)
        if media:
            await self.session.delete(media)
            await self.session.flush()
            return True
        return False
    
    # Availability operations
    async def add_availability(self, availability: Availability) -> Availability:
        """Add availability slot"""
        self.session.add(availability)
        await self.session.flush()
        await self.session.refresh(availability)
        return availability
    
    async def get_availability(self, availability_id: UUID) -> Availability | None:
        """Get availability by ID"""
        result = await self.session.execute(
            select(Availability).where(Availability.id == availability_id)
        )
        return result.scalar_one_or_none()
    
    async def update_availability(self, availability: Availability) -> Availability:
        """Update availability"""
        await self.session.flush()
        await self.session.refresh(availability)
        return availability
    
    async def delete_availability(self, availability_id: UUID) -> bool:
        """Delete availability"""
        availability = await self.get_availability(availability_id)
        if availability:
            await self.session.delete(availability)
            await self.session.flush()
            return True
        return False

