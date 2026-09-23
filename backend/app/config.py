from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, populated from environment variables / .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_ENV: Literal["development", "test", "production"] = "development"

    DATABASE_URL: str = "postgresql+psycopg2://ols_user:ols_password@localhost:5432/ols_db"

    # Redis is an optional cache. Production must not point this at localhost:
    # a managed web service has no Redis server running there.
    REDIS_URL: str = "redis://localhost:6379/0"

    JWT_SECRET: str = "insecure-dev-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""

    MAX_UPLOAD_MB: int = Field(default=20, ge=1, le=100)

    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    MEDIA_ROOT: str = "media"

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        if self.APP_ENV != "production":
            return self

        if self.JWT_SECRET == "insecure-dev-secret-change-me" or len(self.JWT_SECRET) < 32:
            raise ValueError("JWT_SECRET must be a unique value of at least 32 characters in production")

        cloudinary_values = (
            self.CLOUDINARY_CLOUD_NAME,
            self.CLOUDINARY_API_KEY,
            self.CLOUDINARY_API_SECRET,
        )
        if not all(cloudinary_values):
            raise ValueError("Cloudinary credentials are required in production for durable uploads and certificates")

        return self


settings = Settings()
