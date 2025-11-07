"""User service layer"""

from datetime import datetime, timedelta
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.security import (
    create_access_token,
    hash_password,
    validate_password_strength,
    verify_password,
)
from app.domain.users.models import OAuthIdentity, User, UserRole, UserStatus
from app.domain.users.repo import UserRepository
from app.domain.users.schemas import (
    OAuthIdentityCreate,
    TokenResponse,
    UserCreate,
    UserLogin,
    UserUpdate,
)
from app.settings import get_settings

settings = get_settings()


class UserService:
    """Business logic for user operations"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = UserRepository(session)
    
    async def create_user(self, user_data: UserCreate) -> User:
        """Create a new user"""
        # Check if user already exists
        existing_user = await self.repo.get_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
        
        # Validate password strength
        if not validate_password_strength(user_data.password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password does not meet security requirements",
            )
        
        # Create user with ACTIVE status (verification can be done later)
        user = User(
            email=user_data.email,
            password_hash=hash_password(user_data.password),
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            phone=user_data.phone,
            role=user_data.role,
            status=UserStatus.ACTIVE,  # Allow login without verification
        )
        
        user = await self.repo.create(user)
        
        # TODO: Send verification email
        # TODO: Publish UserCreated event
        
        return user
    
    async def authenticate_user(self, credentials: UserLogin) -> TokenResponse:
        """Authenticate user and return access token"""
        # Get user by email
        user = await self.repo.get_by_email(credentials.email)
        
        if not user or not user.password_hash:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )
        
        # Verify password
        if not verify_password(credentials.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )
        
        # Check if user account is not suspended/inactive
        # Allow PENDING_VERIFICATION and ACTIVE users to login
        if user.status in [UserStatus.SUSPENDED, UserStatus.INACTIVE]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Account is {user.status.value}",
            )
        
        # Update last login
        user.last_login_at = datetime.utcnow()
        await self.repo.update(user)
        
        # Create access token
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.value,
        }
        
        access_token = create_access_token(
            token_data,
            expires_delta=timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES),
        )
        
        return TokenResponse(
            access_token=access_token,
            expires_in=settings.SESSION_TIMEOUT_MINUTES * 60,
        )
    
    async def get_user(self, user_id: UUID) -> User:
        """Get user by ID"""
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return user
    
    async def get_user_by_email(self, email: str) -> User:
        """Get user by email"""
        user = await self.repo.get_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return user
    
    async def update_user(self, user_id: UUID, user_data: UserUpdate) -> User:
        """Update user information"""
        user = await self.get_user(user_id)
        
        # Update fields
        if user_data.first_name is not None:
            user.first_name = user_data.first_name
        
        if user_data.last_name is not None:
            user.last_name = user_data.last_name
        
        if user_data.phone is not None:
            user.phone = user_data.phone
        
        if user_data.bio is not None:
            user.bio = user_data.bio
        
        if user_data.avatar_url is not None:
            user.avatar_url = user_data.avatar_url
        
        if user_data.university is not None:
            user.university = user_data.university
        
        if user_data.student_id is not None:
            user.student_id = user_data.student_id
        
        user = await self.repo.update(user)
        
        # TODO: Publish UserUpdated event
        
        return user
    
    async def list_users(
        self,
        skip: int = 0,
        limit: int = 100,
        role: UserRole | None = None,
        status: UserStatus | None = None,
    ) -> tuple[list[User], int]:
        """List users with pagination and filtering"""
        users = await self.repo.get_all(skip=skip, limit=limit, role=role, status=status)
        total = await self.repo.count(role=role, status=status)
        return users, total
    
    async def delete_user(self, user_id: UUID) -> None:
        """Delete user"""
        deleted = await self.repo.delete(user_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        
        # TODO: Publish UserDeleted event
    
    async def link_oauth_identity(
        self,
        user_id: UUID,
        oauth_data: OAuthIdentityCreate,
    ) -> OAuthIdentity:
        """Link OAuth identity to user"""
        user = await self.get_user(user_id)
        
        # Check if OAuth identity already exists
        existing = await self.repo.get_oauth_identity(
            oauth_data.provider,
            oauth_data.provider_user_id,
        )
        
        if existing:
            if existing.user_id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="OAuth identity already linked to another user",
                )
            return existing
        
        # Create OAuth identity
        oauth_identity = OAuthIdentity(
            provider=oauth_data.provider,
            provider_user_id=oauth_data.provider_user_id,
            access_token=oauth_data.access_token,
            refresh_token=oauth_data.refresh_token,
        )
        
        return await self.repo.add_oauth_identity(user_id, oauth_identity)
    
    async def activate_user(self, user_id: UUID) -> User:
        """Activate user account"""
        user = await self.get_user(user_id)
        user.status = UserStatus.ACTIVE
        user.email_verified = True
        return await self.repo.update(user)
    
    async def suspend_user(self, user_id: UUID) -> User:
        """Suspend user account"""
        user = await self.get_user(user_id)
        user.status = UserStatus.SUSPENDED
        return await self.repo.update(user)

