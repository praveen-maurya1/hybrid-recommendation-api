
from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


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

    @field_validator("APP_ENV")
    @classmethod
    def validate_app_env(cls, value):
        value = value.lower()
        allowed = {"development", "testing", "production"}

        if value not in allowed:
            raise ValueError(f"APP_ENV must be one of: {allowed}")

        return value

    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, value):
        value = value.upper()
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}

        if value not in allowed:
            raise ValueError(f"Invalid LOG_LEVEL: {value}")

        return value

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.APP_ENV == "production":
            if self.DEBUG:
                raise ValueError("DEBUG must be False in production.")

            if self.DB_ECHO:
                raise ValueError("DB_ECHO must be False in production.")

        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
