"""Main API router for version 1"""

from fastapi import APIRouter

from app.domain.users.router import router as users_router

# Create main API router
api_router = APIRouter()


@api_router.get("/ping", tags=["System"])
async def ping() -> dict[str, str]:
    """Simple ping endpoint"""
    return {"message": "pong"}


# Domain routers
api_router.include_router(users_router, prefix="/users", tags=["Users"])

from app.domain.properties.router import router as properties_router
api_router.include_router(properties_router, prefix="/properties", tags=["Properties"])

from app.domain.search.router import router as search_router
api_router.include_router(search_router, prefix="/search", tags=["Search"])

from app.domain.bookings.router import router as bookings_router
api_router.include_router(bookings_router, prefix="/bookings", tags=["Bookings"])

from app.domain.payments.router import router as payments_router
api_router.include_router(payments_router, prefix="/payments", tags=["Payments"])
# TODO: Include messaging router
# TODO: Include security_reg router
# TODO: Include events router
# TODO: Include ticketing router
# TODO: Include orders router
# TODO: Include analytics router

