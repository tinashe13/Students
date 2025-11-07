"""User API routes"""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.dto import PaginatedResponse, PaginationParams
from app.db.base import get_db
from app.domain.users.models import UserRole, UserStatus
from app.domain.users.schemas import (
    TokenResponse,
    UserCreate,
    UserLogin,
    UserPublic,
    UserResponse,
    UserUpdate,
)
from app.domain.users.service import UserService

router = APIRouter()


def get_user_service(session: AsyncSession = Depends(get_db)) -> UserService:
    """Dependency to get user service"""
    return UserService(session)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserCreate,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Register a new user"""
    user = await service.create_user(user_data)
    return UserResponse.model_validate(user)


@router.post("/login", response_model=TokenResponse)
async def login(
    credentials: UserLogin,
    service: UserService = Depends(get_user_service),
) -> TokenResponse:
    """Login and get access token"""
    return await service.authenticate_user(credentials)


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    service: UserService = Depends(get_user_service),
    # TODO: Add current_user dependency from JWT
) -> UserResponse:
    """Get current authenticated user"""
    # TODO: Get user_id from JWT token
    # For now, return a placeholder response
    raise NotImplementedError("Authentication not yet implemented")


@router.patch("/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    service: UserService = Depends(get_user_service),
    # TODO: Add current_user dependency from JWT
) -> UserResponse:
    """Update current authenticated user"""
    # TODO: Get user_id from JWT token
    # For now, return a placeholder response
    raise NotImplementedError("Authentication not yet implemented")


@router.get("", response_model=PaginatedResponse[UserResponse])
async def list_users(
    pagination: PaginationParams = Depends(),
    role: UserRole | None = Query(None, description="Filter by role"),
    status_filter: UserStatus | None = Query(None, alias="status", description="Filter by status"),
    service: UserService = Depends(get_user_service),
    # TODO: Require admin role
) -> PaginatedResponse[UserResponse]:
    """List all users (admin only)"""
    users, total = await service.list_users(
        skip=pagination.offset,
        limit=pagination.limit,
        role=role,
        status=status_filter,
    )
    
    return PaginatedResponse.create(
        items=[UserResponse.model_validate(user) for user in users],
        total=total,
        pagination=pagination,
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
    # TODO: Require admin role or same user
) -> UserResponse:
    """Get user by ID (admin only or self)"""
    user = await service.get_user(user_id)
    return UserResponse.model_validate(user)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    user_data: UserUpdate,
    service: UserService = Depends(get_user_service),
    # TODO: Require admin role or same user
) -> UserResponse:
    """Update user by ID (admin only or self)"""
    user = await service.update_user(user_id, user_data)
    return UserResponse.model_validate(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
    # TODO: Require admin role
) -> None:
    """Delete user by ID (admin only)"""
    await service.delete_user(user_id)


@router.post("/{user_id}/activate", response_model=UserResponse)
async def activate_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
    # TODO: Require admin role
) -> UserResponse:
    """Activate user account (admin only)"""
    user = await service.activate_user(user_id)
    return UserResponse.model_validate(user)


@router.post("/{user_id}/suspend", response_model=UserResponse)
async def suspend_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
    # TODO: Require admin role
) -> UserResponse:
    """Suspend user account (admin only)"""
    user = await service.suspend_user(user_id)
    return UserResponse.model_validate(user)


@router.get("/{user_id}/public", response_model=UserPublic)
async def get_user_public(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
) -> UserPublic:
    """Get public user information (no authentication required)"""
    user = await service.get_user(user_id)
    return UserPublic.model_validate(user)

