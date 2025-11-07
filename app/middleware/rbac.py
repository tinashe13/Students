"""Role-Based Access Control (RBAC) utilities"""

from enum import Enum
from functools import wraps
from typing import Callable

from fastapi import HTTPException, Request, status


class UserRole(str, Enum):
    """User roles in the system"""
    STUDENT = "student"
    LANDLORD = "landlord"
    ORGANISER = "organiser"
    SECURITY_COMPANY = "security_company"
    ADMIN = "admin"


def require_roles(*allowed_roles: UserRole) -> Callable:
    """Decorator to require specific roles for endpoint access"""
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get request from kwargs
            request: Request | None = kwargs.get("request")
            
            if not request:
                # Try to find request in args
                for arg in args:
                    if isinstance(arg, Request):
                        request = arg
                        break
            
            if not request:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Request object not found",
                )
            
            # TODO: Get user roles from request.state (set by AuthMiddleware)
            # user_roles = getattr(request.state, "user_roles", [])
            
            # For now, allow all requests
            # if not any(role in allowed_roles for role in user_roles):
            #     raise HTTPException(
            #         status_code=status.HTTP_403_FORBIDDEN,
            #         detail="Insufficient permissions",
            #     )
            
            return await func(*args, **kwargs)
        
        return wrapper
    
    return decorator


def is_admin(request: Request) -> bool:
    """Check if current user is an admin"""
    user_roles = getattr(request.state, "user_roles", [])
    return UserRole.ADMIN in user_roles


def is_landlord(request: Request) -> bool:
    """Check if current user is a landlord"""
    user_roles = getattr(request.state, "user_roles", [])
    return UserRole.LANDLORD in user_roles


def is_student(request: Request) -> bool:
    """Check if current user is a student"""
    user_roles = getattr(request.state, "user_roles", [])
    return UserRole.STUDENT in user_roles

