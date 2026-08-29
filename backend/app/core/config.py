import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "CampusRAG API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    ENVIRONMENT: str = "development"
    ALLOW_SQLITE_FALLBACK: bool = True
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    
    # Frontend CORS
    FRONTEND_URL: str = "http://localhost:3000"
    
    # Supabase
    SUPABASE_URL: Optional[str] = None
    SUPABASE_SERVICE_ROLE_KEY: Optional[str] = None
    SUPABASE_ANON_KEY: Optional[str] = None
    DATABASE_URL: Optional[str] = None
    
    # Gemini
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-1.5-flash"
    EMBEDDING_MODEL: str = "models/text-embedding-004"
    
    # Security
    JWT_SECRET: str = "development-secret-jwt-key-minimum-32-chars-long"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True
    )

settings = Settings()
print("SUPABASE_URL:", settings.SUPABASE_URL)
print("SUPABASE_ANON_KEY loaded:", bool(settings.SUPABASE_ANON_KEY))
print("DATABASE_URL:", settings.DATABASE_URL)