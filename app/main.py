"""FastAPI application entry point"""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.middleware.auth import AuthMiddleware
from app.middleware.correlation_id import CorrelationIdMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.settings import get_settings
from app.telemetry import setup_telemetry
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan handler"""
    # Startup
    print("🚀 Starting Students Hub API...")
    
    # Initialize telemetry
    setup_telemetry()
    
    # TODO: Initialize database connection pool
    # TODO: Initialize Redis connection pool
    # TODO: Initialize Kafka producer/consumer
    # TODO: Initialize MinIO client
    
    yield
    
    # Shutdown
    print("👋 Shutting down Students Hub API...")
    # TODO: Close database connections
    # TODO: Close Redis connections
    # TODO: Close Kafka connections


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="FastAPI-based Students Hub platform with microservice-ready architecture",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Instrument FastAPI with OpenTelemetry
FastAPIInstrumentor.instrument_app(app)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_CREDENTIALS,
    allow_methods=settings.CORS_METHODS,
    allow_headers=settings.CORS_HEADERS,
)

# Add custom middleware
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(AuthMiddleware)

# Include API routers
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
async def root() -> dict[str, str]:
    """Root endpoint"""
    return {
        "message": "Welcome to Students Hub API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }


@app.get("/healthz", tags=["Health"])
async def health_check() -> dict[str, str]:
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/readyz", tags=["Health"])
async def readiness_check() -> dict[str, str]:
    """Readiness check endpoint"""
    # TODO: Check database connection
    # TODO: Check Redis connection
    # TODO: Check Kafka connection
    return {"status": "ready"}


@app.get("/metrics", tags=["Metrics"])
async def metrics() -> JSONResponse:
    """Prometheus metrics endpoint"""
    # TODO: Implement Prometheus metrics export
    return JSONResponse(content={"metrics": "not_implemented"})


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )

