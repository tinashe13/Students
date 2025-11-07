"""Search API routes"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db
from app.domain.search.schemas import PropertySearchQuery, PropertySearchResponse
from app.domain.search.service import SearchService

router = APIRouter()


def get_search_service(session: AsyncSession = Depends(get_db)) -> SearchService:
    """Dependency to get search service"""
    return SearchService(session)


@router.get("/properties", response_model=PropertySearchResponse)
async def search_properties(
    query: PropertySearchQuery = Depends(),
    service: SearchService = Depends(get_search_service),
) -> PropertySearchResponse:
    """
    Search for properties with full-text search and filtering
    
    - **query**: Search text (searches in title and description)
    - **city**: Filter by city
    - **property_type**: Filter by property type
    - **bedrooms**: Filter by number of bedrooms
    - **min_price, max_price**: Filter by price range
    - **furnished**: Filter by furnished status
    - **sort_by**: Sort results (relevance, price_asc, price_desc, newest)
    """
    return await service.search_properties(query)

