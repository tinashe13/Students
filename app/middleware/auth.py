"""Authentication and authorization middleware"""

from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware for JWT authentication and RBAC"""
    
    # Public paths that don't require authentication
    PUBLIC_PATHS = {
        "/",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/healthz",
        "/readyz",
        "/metrics",
    }
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Validate JWT token and extract user context"""
        
        # Skip authentication for public paths
        if request.url.path in self.PUBLIC_PATHS:
            return await call_next(request)
        
        # TODO: Extract JWT token from Authorization header
        # TODO: Validate token with Keycloak
        # TODO: Extract user ID and roles
        # TODO: Store in request.state for access in handlers
        
        # For now, just pass through
        response = await call_next(request)
        return response

