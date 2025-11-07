"""User domain schemas (Pydantic models)"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.domain.users.models import UserRole, UserStatus


class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    phone: str | None = Field(None, max_length=20)
    role: UserRole = UserRole.STUDENT


class UserCreate(UserBase):
    """Schema for creating a user"""
    password: str = Field(..., min_length=8, max_length=100)
    
    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        # Add more password validation as needed
        return v


class UserUpdate(BaseModel):
    """Schema for updating a user"""
    first_name: str | None = Field(None, min_length=1, max_length=100)
    last_name: str | None = Field(None, min_length=1, max_length=100)
    phone: str | None = Field(None, max_length=20)
    bio: str | None = None
    avatar_url: str | None = None
    university: str | None = Field(None, max_length=255)
    student_id: str | None = Field(None, max_length=100)


class UserResponse(UserBase):
    """Schema for user response"""
    id: UUID
    email_verified: bool
    phone_verified: bool
    status: UserStatus
    bio: str | None
    avatar_url: str | None
    date_of_birth: datetime | None
    university: str | None
    student_id: str | None
    created_at: datetime
    updated_at: datetime
    last_login_at: datetime | None
    
    model_config = {"from_attributes": True}


class UserPublic(BaseModel):
    """Public user information (limited fields)"""
    id: UUID
    first_name: str
    last_name: str
    avatar_url: str | None
    role: UserRole
    
    model_config = {"from_attributes": True}


class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Schema for token response"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class OAuthIdentityCreate(BaseModel):
    """Schema for creating OAuth identity"""
    provider: str
    provider_user_id: str
    access_token: str | None = None
    refresh_token: str | None = None
    provider_data: dict | None = None


class OAuthIdentityResponse(BaseModel):
    """Schema for OAuth identity response"""
    id: UUID
    provider: str
    provider_user_id: str
    created_at: datetime
    
    model_config = {"from_attributes": True}

