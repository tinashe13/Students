"""HTTP client utilities"""

from typing import Any

import httpx

from app.settings import get_settings

settings = get_settings()


class HTTPClient:
    """Async HTTP client for external API calls"""
    
    def __init__(self) -> None:
        self.client: httpx.AsyncClient | None = None
    
    async def __aenter__(self) -> "HTTPClient":
        """Async context manager entry"""
        self.client = httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
        )
        return self
    
    async def __aexit__(self, *args: Any) -> None:
        """Async context manager exit"""
        if self.client:
            await self.client.aclose()
    
    async def get(
        self,
        url: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """Make GET request"""
        if not self.client:
            raise RuntimeError("HTTP client not initialized")
        
        return await self.client.get(url, params=params, headers=headers)
    
    async def post(
        self,
        url: str,
        json: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """Make POST request"""
        if not self.client:
            raise RuntimeError("HTTP client not initialized")
        
        return await self.client.post(url, json=json, data=data, headers=headers)
    
    async def put(
        self,
        url: str,
        json: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """Make PUT request"""
        if not self.client:
            raise RuntimeError("HTTP client not initialized")
        
        return await self.client.put(url, json=json, headers=headers)
    
    async def patch(
        self,
        url: str,
        json: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """Make PATCH request"""
        if not self.client:
            raise RuntimeError("HTTP client not initialized")
        
        return await self.client.patch(url, json=json, headers=headers)
    
    async def delete(
        self,
        url: str,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """Make DELETE request"""
        if not self.client:
            raise RuntimeError("HTTP client not initialized")
        
        return await self.client.delete(url, headers=headers)


async def get_http_client() -> HTTPClient:
    """Get HTTP client instance"""
    return HTTPClient()

