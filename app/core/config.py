from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class Settings(BaseSettings):

    APP_NAME: str = "Hybrid Recommendation API"
    APP_ENV: str = "development"
    DEBUG: bool = False

    DATABASE_URL: str
    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800
    DB_CONNECT_TIMEOUT: int = 10
    API_V1_PREFIX: str = "/api/v1"

    LOG_LEVEL: str = "INFO"




    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, value):
        allowed_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}

        value = value.upper()

        if value not in allowed_levels:
            raise ValueError(
                f"Invalid LOG_LEVEL: {value}. " f"Allowed values: {allowed_levels}"
            )

        return value
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=True, extra="ignore"
    )


settings = Settings()
