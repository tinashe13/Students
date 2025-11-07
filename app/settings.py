"""Application settings and configuration"""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=".env" if __import__("os").path.exists(".env") else None,
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )
    
    # Application
    APP_NAME: str = "Students Hub"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = True
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    SECRET_KEY: str = Field(..., min_length=32)
    
    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_ECHO: bool = False
    
    # Redis
    REDIS_URL: str
    REDIS_MAX_CONNECTIONS: int = 50
    
    # MinIO / S3
    MINIO_ENDPOINT: str
    MINIO_ACCESS_KEY: str
    MINIO_SECRET_KEY: str
    MINIO_BUCKET_NAME: str = "students-hub"
    MINIO_SECURE: bool = False
    
    # Keycloak / OIDC
    KEYCLOAK_URL: str
    KEYCLOAK_REALM: str = "students-hub"
    KEYCLOAK_CLIENT_ID: str = "students-hub-api"
    KEYCLOAK_CLIENT_SECRET: str
    JWT_ALGORITHM: str = "RS256"
    JWT_ISSUER: str
    
    # Kafka
    KAFKA_BOOTSTRAP_SERVERS: str
    KAFKA_GROUP_ID: str = "students-hub"
    KAFKA_AUTO_OFFSET_RESET: Literal["earliest", "latest"] = "earliest"
    KAFKA_ENABLE_AUTO_COMMIT: bool = False
    
    # Elasticsearch
    SEARCH_BACKEND: Literal["postgres", "elasticsearch"] = "postgres"
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    ELASTICSEARCH_INDEX_PREFIX: str = "students_hub"
    
    # Payment Providers
    STRIPE_API_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""
    PAYSTACK_SECRET_KEY: str = ""
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_BURST: int = 10
    
    # CORS
    CORS_ORIGINS: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    CORS_CREDENTIALS: bool = True
    CORS_METHODS: list[str] = Field(
        default_factory=lambda: ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
    )
    CORS_HEADERS: list[str] = Field(default_factory=lambda: ["*"])
    
    # OpenTelemetry
    OTEL_EXPORTER_OTLP_ENDPOINT: str = "http://localhost:4318"
    OTEL_SERVICE_NAME: str = "students-hub"
    OTEL_TRACES_EXPORTER: str = "otlp"
    OTEL_METRICS_EXPORTER: str = "otlp"
    OTEL_LOGS_EXPORTER: str = "otlp"
    
    # Worker Settings
    WORKER_CONCURRENCY: int = 4
    WORKER_PREFETCH_MULTIPLIER: int = 4
    
    # Idempotency
    IDEMPOTENCY_TTL_HOURS: int = 24
    
    # File Upload
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_IMAGE_TYPES: list[str] = Field(
        default_factory=lambda: ["image/jpeg", "image/png", "image/webp"]
    )
    
    # Security
    BCRYPT_ROUNDS: int = 12
    PASSWORD_MIN_LENGTH: int = 8
    SESSION_TIMEOUT_MINUTES: int = 60
    
    # Feature Flags
    FEATURE_ELASTICSEARCH: bool = False
    FEATURE_WEBSOCKET_CHAT: bool = True
    FEATURE_PAYMENT_STRIPE: bool = True
    FEATURE_PAYMENT_PAYSTACK: bool = False
    
    # External Services
    SECURITY_PROVIDER_WEBHOOK_URL: str = ""
    SECURITY_PROVIDER_API_KEY: str = ""
    
    # Booking Settings
    BOOKING_HOLD_TTL_MINUTES: int = 15
    BOOKING_DEPOSIT_PERCENTAGE: int = 20
    
    # Ticketing Settings
    TICKET_HOLD_TTL_SECONDS: int = 300
    TICKET_MAX_PER_USER: int = 10
    
    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | list[str]) -> list[str]:
        """Parse CORS origins from string or list"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @field_validator("CORS_METHODS", mode="before")
    @classmethod
    def parse_cors_methods(cls, v: str | list[str]) -> list[str]:
        """Parse CORS methods from string or list"""
        if isinstance(v, str):
            return [method.strip() for method in v.split(",")]
        return v
    
    @field_validator("CORS_HEADERS", mode="before")
    @classmethod
    def parse_cors_headers(cls, v: str | list[str]) -> list[str]:
        """Parse CORS headers from string or list"""
        if isinstance(v, str):
            return [header.strip() for header in v.split(",")]
        return v
    
    @field_validator("ALLOWED_IMAGE_TYPES", mode="before")
    @classmethod
    def parse_allowed_image_types(cls, v: str | list[str]) -> list[str]:
        """Parse allowed image types from string or list"""
        if isinstance(v, str):
            return [img_type.strip() for img_type in v.split(",")]
        return v


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()

