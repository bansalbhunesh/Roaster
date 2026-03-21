"""
🔥 Configuration Management
Enterprise-grade settings for Roast Engine with environment support
"""

from pydantic_settings import BaseSettings
from typing import Optional, List
import os


class Settings(BaseSettings):
    """
    Main configuration class - uses environment variables with defaults
    """

    # ============= App Configuration =============
    app_name: str = "Roast Engine 🔥"
    app_version: str = "2.0.0"
    environment: str = os.getenv("ENVIRONMENT", "development")
    debug: bool = environment == "development"

    # ============= Server Configuration =============
    host: str = "0.0.0.0"
    port: int = int(os.getenv("PORT", 8000))
    workers: int = int(os.getenv("WORKERS", 4))
    reload: bool = debug
    
    # ============= Security =============
    secret_key: str = os.getenv(
        "SECRET_KEY",
        "your-super-secret-key-change-in-production"
    )
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    
    # ============= CORS Configuration =============
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "https://roast-engine.app",
    ]
    allow_credentials: bool = True
    allow_methods: List[str] = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    allow_headers: List[str] = ["*"]

    # ============= LLM Configuration =============
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    primary_model: str = "gpt-4"
    fallback_model: str = "gpt-3.5-turbo"
    temperature: float = 0.7
    max_tokens: int = 2000
    request_timeout: int = 60

    # ============= Database Configuration =============
    database_url: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./roast_engine.db"
    )
    db_echo: bool = debug
    db_pool_size: int = 20
    db_max_overflow: int = 40

    # ============= Redis Configuration =============
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    redis_prefix: str = "roast:"
    cache_ttl: int = 3600  # 1 hour

    # ============= Monitoring & Logging =============
    log_level: str = "INFO"
    sentry_dsn: Optional[str] = os.getenv("SENTRY_DSN", None)
    enable_metrics: bool = True
    metrics_port: int = 9090

    # ============= Roast Engine Configuration =============
    max_roast_length: int = 5000
    min_roast_length: int = 10
    roast_levels: List[str] = ["light", "medium", "savage", "unhinged"]
    roast_styles: List[str] = ["meme", "investor", "dev", "desi", "all"]
    content_types: List[str] = ["resume", "startup_idea", "linkedin", "product", "auto"]

    # ============= Rate Limiting =============
    enable_rate_limit: bool = True
    rate_limit_requests: int = 100
    rate_limit_period: int = 60  # seconds

    # ============= Feature Flags =============
    enable_viral_cards: bool = True
    enable_user_stats: bool = True
    enable_leaderboard: bool = True
    enable_export: bool = True
    enable_api_keys: bool = True
    enable_batch_processing: bool = True

    # ============= Batch Processing =============
    batch_size: int = 10
    batch_timeout: int = 300

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
