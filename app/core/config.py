
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings): #BaseSettings: Environment variables automatically read karta hai.
    APP_NAME: str = "Hybrid Recommendation API"
    APP_ENV: str = "development"
    # DEBUG: bool = True
    DEBUG: bool = False
    DB_ECHO: bool = False
    DATABASE_URL: str

    model_config = SettingsConfigDict( #SettingsConfigDict: .env file configuration define karta hai.
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
