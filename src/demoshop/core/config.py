"""
Configuration settings for the API.
Values come from environment variables; the defaults below suit a local run.
"""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application configuration settings loaded from environment variables."""

    API_VERSION: str = "v1"
    API_HOST: str = "localhost"
    API_PORT: int = 8000
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    KEY_TTL_SECONDS: int = 14400

def get_settings() -> Settings:
    """Get application settings."""
    return Settings()
