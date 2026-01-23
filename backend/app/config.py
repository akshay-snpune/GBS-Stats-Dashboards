"""Configuration settings for the application."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """
    
    # Application
    app_name: str = "GBS Statistics Aggregation Platform"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # API
    api_prefix: str = "/api"
    
    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Statistics
    max_statistics_per_request: int = 1000
    default_aggregation_window_minutes: int = 60
    
    # External Apps
    external_app_timeout_seconds: int = 30
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
