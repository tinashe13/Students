"""User repository for database operations"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.users.models import OAuthIdentity, User, UserRole, UserStatus


class UserRepository:
    """Repository for User database operations"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, user: User) -> User:
        """Create a new user"""
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user
    
    async def get_by_id(self, user_id: UUID) -> User | None:
        """Get user by ID"""
        result = await self.session.execute(
            select(User)
            .where(User.id == user_id)
            .options(selectinload(User.oauth_identities))
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> User | None:
        """Get user by email"""
        result = await self.session.execute(
            select(User)
            .where(User.email == email)
            .options(selectinload(User.oauth_identities))
        )
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        role: UserRole | None = None,
        status: UserStatus | None = None,
    ) -> list[User]:
        """Get all users with optional filtering"""
        query = select(User)
        
        if role:
            query = query.where(User.role == role)
        
        if status:
            query = query.where(User.status == status)
        
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def count(
        self,
        role: UserRole | None = None,
        status: UserStatus | None = None,
    ) -> int:
        """Count users with optional filtering"""
        from sqlalchemy import func
        
        query = select(func.count(User.id))
        
        if role:
            query = query.where(User.role == role)
        
        if status:
            query = query.where(User.status == status)
        
        result = await self.session.execute(query)
        return result.scalar_one()
    
    async def update(self, user: User) -> User:
        """Update user"""
        await self.session.flush()
        await self.session.refresh(user)
        return user
    
    async def delete(self, user_id: UUID) -> bool:
        """Delete user"""
        user = await self.get_by_id(user_id)
        if user:
            await self.session.delete(user)
            await self.session.flush()
            return True
        return False
    
    async def add_oauth_identity(
        self,
        user_id: UUID,
        oauth_identity: OAuthIdentity,
    ) -> OAuthIdentity:
        """Add OAuth identity to user"""
        oauth_identity.user_id = user_id
        self.session.add(oauth_identity)
        await self.session.flush()
        await self.session.refresh(oauth_identity)
        return oauth_identity
    
    async def get_oauth_identity(
        self,
        provider: str,
        provider_user_id: str,
    ) -> OAuthIdentity | None:
        """Get OAuth identity by provider and provider user ID"""
        result = await self.session.execute(
            select(OAuthIdentity)
            .where(
                OAuthIdentity.provider == provider,
                OAuthIdentity.provider_user_id == provider_user_id,
            )
            .options(selectinload(OAuthIdentity.user))
        )
        return result.scalar_one_or_none()

