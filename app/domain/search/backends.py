"""Search backend implementations"""

import time
from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy import and_, func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.properties.models import Property, PropertyStatus
from app.domain.search.schemas import PropertySearchQuery, PropertySearchResult
from app.settings import get_settings

settings = get_settings()


class SearchBackend(ABC):
    """Abstract base class for search backends"""
    
    @abstractmethod
    async def search_properties(
        self,
        query: PropertySearchQuery,
    ) -> tuple[list[dict[str, Any]], int, float]:
        """
        Search properties and return results
        
        Returns:
            tuple: (results, total_count, time_taken_ms)
        """
        pass


class PostgresSearchBackend(SearchBackend):
    """PostgreSQL Full-Text Search backend"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def search_properties(
        self,
        query: PropertySearchQuery,
    ) -> tuple[list[dict[str, Any]], int, float]:
        """Search properties using PostgreSQL FTS"""
        start_time = time.time()
        
        # Base query - only active properties
        base_query = select(Property).where(Property.status == PropertyStatus.ACTIVE)
        
        # Build filter conditions
        conditions = []
        
        # Full-text search on title and description
        if query.query:
            # Create ts_vector from title and description
            ts_query = func.to_tsquery("english", query.query.replace(" ", " & "))
            ts_vector = func.to_tsvector(
                "english",
                func.concat(Property.title, " ", Property.description)
            )
            conditions.append(ts_vector.op("@@")(ts_query))
        
        # Location filters
        if query.city:
            conditions.append(Property.city.ilike(f"%{query.city}%"))
        
        if query.state:
            conditions.append(Property.state.ilike(f"%{query.state}%"))
        
        # Property type filter
        if query.property_type:
            conditions.append(Property.property_type == query.property_type)
        
        # Bedroom filter
        if query.bedrooms is not None:
            conditions.append(Property.bedrooms == query.bedrooms)
        
        # Bathroom filter
        if query.bathrooms is not None:
            conditions.append(Property.bathrooms == query.bathrooms)
        
        # Price range filter
        if query.min_price is not None:
            conditions.append(Property.price_per_month >= query.min_price)
        
        if query.max_price is not None:
            conditions.append(Property.price_per_month <= query.max_price)
        
        # Feature filters
        if query.furnished is not None:
            conditions.append(Property.furnished == query.furnished)
        
        if query.pets_allowed is not None:
            conditions.append(Property.pets_allowed == query.pets_allowed)
        
        if query.smoking_allowed is not None:
            conditions.append(Property.smoking_allowed == query.smoking_allowed)
        
        # Apply all conditions
        if conditions:
            base_query = base_query.where(and_(*conditions))
        
        # Sorting
        if query.sort_by == "price_asc":
            base_query = base_query.order_by(Property.price_per_month.asc())
        elif query.sort_by == "price_desc":
            base_query = base_query.order_by(Property.price_per_month.desc())
        elif query.sort_by == "newest":
            base_query = base_query.order_by(Property.created_at.desc())
        elif query.sort_by == "relevance" and query.query:
            # Order by ts_rank for relevance
            ts_query = func.to_tsquery("english", query.query.replace(" ", " & "))
            ts_vector = func.to_tsvector(
                "english",
                func.concat(Property.title, " ", Property.description)
            )
            base_query = base_query.order_by(
                func.ts_rank(ts_vector, ts_query).desc()
            )
        else:
            base_query = base_query.order_by(Property.created_at.desc())
        
        # Get total count
        count_query = select(func.count()).select_from(base_query.subquery())
        count_result = await self.session.execute(count_query)
        total = count_result.scalar_one()
        
        # Apply pagination
        offset = (query.page - 1) * query.page_size
        base_query = base_query.offset(offset).limit(query.page_size)
        
        # Execute query
        result = await self.session.execute(base_query)
        properties = list(result.scalars().all())
        
        # Convert to dictionaries
        results = []
        for prop in properties:
            primary_image = None
            if prop.media:
                primary_images = [m for m in prop.media if m.is_primary]
                if primary_images:
                    primary_image = primary_images[0].url
                elif prop.media:
                    primary_image = prop.media[0].url
            
            results.append({
                "id": prop.id,
                "title": prop.title,
                "description": prop.description,
                "property_type": prop.property_type,
                "city": prop.city,
                "state": prop.state,
                "address": prop.address,
                "bedrooms": prop.bedrooms,
                "bathrooms": prop.bathrooms,
                "price_per_month": prop.price_per_month,
                "currency": prop.currency,
                "furnished": prop.furnished,
                "pets_allowed": prop.pets_allowed,
                "smoking_allowed": prop.smoking_allowed,
                "primary_image_url": primary_image,
                "relevance_score": None,
            })
        
        elapsed_ms = (time.time() - start_time) * 1000
        
        return results, total, elapsed_ms


class ElasticsearchBackend(SearchBackend):
    """Elasticsearch backend for advanced search"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
        # TODO: Initialize Elasticsearch client
        # self.es_client = Elasticsearch([settings.ELASTICSEARCH_URL])
    
    async def search_properties(
        self,
        query: PropertySearchQuery,
    ) -> tuple[list[dict[str, Any]], int, float]:
        """Search properties using Elasticsearch"""
        start_time = time.time()
        
        # TODO: Implement Elasticsearch search
        # Build query DSL
        # Execute search
        # Convert results
        
        # For now, fall back to PostgreSQL
        postgres_backend = PostgresSearchBackend(self.session)
        return await postgres_backend.search_properties(query)


def get_search_backend(session: AsyncSession) -> SearchBackend:
    """Factory function to get appropriate search backend"""
    if settings.SEARCH_BACKEND == "elasticsearch" and settings.FEATURE_ELASTICSEARCH:
        return ElasticsearchBackend(session)
    else:
        return PostgresSearchBackend(session)

