"""Search service layer"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.search.backends import get_search_backend
from app.domain.search.schemas import PropertySearchQuery, PropertySearchResponse, PropertySearchResult


class SearchService:
    """Business logic for search operations"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.backend = get_search_backend(session)
    
    async def search_properties(
        self,
        query: PropertySearchQuery,
    ) -> PropertySearchResponse:
        """Search for properties"""
        # Execute search
        results, total, took_ms = await self.backend.search_properties(query)
        
        # Convert to Pydantic models
        search_results = [PropertySearchResult(**result) for result in results]
        
        # Calculate pages
        pages = (total + query.page_size - 1) // query.page_size
        
        # TODO: Log search query for analytics
        
        return PropertySearchResponse(
            query=query.query,
            results=search_results,
            total=total,
            page=query.page,
            page_size=query.page_size,
            pages=pages,
            took_ms=took_ms,
        )

