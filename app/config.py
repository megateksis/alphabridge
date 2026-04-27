from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    JWT_SECRET_KEY: str = "change-me-in-production"
    ENCRYPTION_KEY: str = ""
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/instagram.db"
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"
    WEBHOOK_SECRET: str = ""
    LOG_LEVEL: str = "INFO"
    SYNC_INTERVAL_MINUTES: int = 15
    ENABLE_SWAGGER: bool = True
    CORS_ORIGINS: List[str] = ["*"]
    INSTAGRAM_CHALLENGE_DELAY: int = 5
    INSTAGRAM_MAX_RETRIES: int = 3
    SESSIONS_DIR: str = "./sessions"
    LOGS_DIR: str = "./logs"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
