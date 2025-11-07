"""Seed data script for development and testing"""

import asyncio
from datetime import datetime, timedelta
from decimal import Decimal
from uuid import uuid4

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.settings import get_settings
from app.common.security import hash_password
from app.domain.users.models import User, UserRole, UserStatus
from app.domain.properties.models import (
    Property,
    PropertyType,
    PropertyStatus,
    Amenity,
    PropertyAmenity,
)

settings = get_settings()


async def seed_database():
    """Seed database with test data"""
    print("🌱 Seeding database...")
    
    # Create engine
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Create admin user
        admin = User(
            id=uuid4(),
            email="admin@studentshub.com",
            password_hash=hash_password("admin123"),
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
            email_verified=True,
        )
        session.add(admin)
        
        # Create landlord
        landlord = User(
            id=uuid4(),
            email="landlord@example.com",
            password_hash=hash_password("password123"),
            first_name="John",
            last_name="Landlord",
            role=UserRole.LANDLORD,
            status=UserStatus.ACTIVE,
            email_verified=True,
        )
        session.add(landlord)
        
        # Create students
        students = []
        for i in range(5):
            student = User(
                id=uuid4(),
                email=f"student{i+1}@university.edu",
                password_hash=hash_password("student123"),
                first_name=f"Student{i+1}",
                last_name="Test",
                role=UserRole.STUDENT,
                status=UserStatus.ACTIVE,
                email_verified=True,
                university="University of Lagos",
                student_id=f"STU{2024000+i+1}",
            )
            students.append(student)
            session.add(student)
        
        # Create amenities
        amenities_data = [
            ("WiFi", "wifi", "utilities"),
            ("Air Conditioning", "ac", "utilities"),
            ("Parking", "parking", "facilities"),
            ("Security", "security", "facilities"),
            ("Generator", "generator", "utilities"),
            ("Swimming Pool", "pool", "facilities"),
            ("Gym", "gym", "facilities"),
            ("Laundry", "laundry", "facilities"),
        ]
        
        amenities = []
        for name, icon, category in amenities_data:
            amenity = Amenity(
                id=uuid4(),
                name=name,
                icon=icon,
                category=category,
            )
            amenities.append(amenity)
            session.add(amenity)
        
        await session.flush()
        
        # Create properties
        properties_data = [
            {
                "title": "Modern 2BR Apartment in Lekki",
                "description": "Beautiful modern apartment with ocean view. Close to universities and shopping centers.",
                "type": PropertyType.APARTMENT,
                "city": "Lagos",
                "bedrooms": 2,
                "price": 450000,
            },
            {
                "title": "Cozy Studio in Yaba",
                "description": "Perfect for students! Walking distance to University of Lagos.",
                "type": PropertyType.STUDIO,
                "city": "Lagos",
                "bedrooms": 1,
                "price": 250000,
            },
            {
                "title": "Shared Room in Student Hall",
                "description": "Affordable accommodation in secure student housing complex.",
                "type": PropertyType.SHARED_ROOM,
                "city": "Lagos",
                "bedrooms": 1,
                "price": 120000,
            },
            {
                "title": "Luxury 3BR House in VI",
                "description": "Spacious family house with modern amenities in Victoria Island.",
                "type": PropertyType.HOUSE,
                "city": "Lagos",
                "bedrooms": 3,
                "price": 850000,
            },
            {
                "title": "Student Hostel Room in Akoka",
                "description": "Clean and safe hostel accommodation near campus.",
                "type": PropertyType.HOSTEL,
                "city": "Lagos",
                "bedrooms": 1,
                "price": 150000,
            },
        ]
        
        for prop_data in properties_data:
            property = Property(
                id=uuid4(),
                landlord_id=landlord.id,
                title=prop_data["title"],
                description=prop_data["description"],
                property_type=prop_data["type"],
                status=PropertyStatus.ACTIVE,
                address=f"{prop_data['bedrooms']} Bedroom, {prop_data['city']}",
                city=prop_data["city"],
                state="Lagos",
                country="Nigeria",
                bedrooms=prop_data["bedrooms"],
                bathrooms=1,
                price_per_month=Decimal(str(prop_data["price"])),
                security_deposit=Decimal(str(prop_data["price"] * 0.2)),
                available_from=datetime.utcnow(),
                minimum_stay_months=6,
                furnished=True,
                published_at=datetime.utcnow(),
            )
            session.add(property)
            
            # Add random amenities to each property
            for amenity in amenities[:4]:  # Add first 4 amenities
                prop_amenity = PropertyAmenity(
                    id=uuid4(),
                    property_id=property.id,
                    amenity_id=amenity.id,
                )
                session.add(prop_amenity)
        
        await session.commit()
        print("✅ Database seeded successfully!")
        print(f"   - Created 1 admin user (admin@studentshub.com / admin123)")
        print(f"   - Created 1 landlord (landlord@example.com / password123)")
        print(f"   - Created 5 students (student1-5@university.edu / student123)")
        print(f"   - Created {len(amenities_data)} amenities")
        print(f"   - Created {len(properties_data)} properties")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())

