"""
Configuration management using Pydantic Settings
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    DATABASE_URL: str = "postgresql://floatchat:floatchat_password@localhost:5432/floatchat_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    DEBUG: bool = True
    
    # LLM
    ENABLE_LLM: bool = True
    LLM_PROVIDER: str = "gemini"
    LLM_API_KEY: str = "AIzaSyA4o93uf1OSFmHNJJoJkA4qiXlNqHF7Y4I"
    LLM_MODEL: str = "gemini-1.5-flash"
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 2048
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    GEMINI_BASE_URL: str = "https://generativelanguage.googleapis.com/v1beta/models"
    
    # Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    
    # Vector Store
    FAISS_INDEX_PATH: str = "./data/faiss_index"
    VECTOR_STORE_TYPE: str = "faiss"
    
    # Data Storage
    DATA_DIR: str = "./data"
    NETCDF_DIR: str = "./data/netcdf"
    PARQUET_DIR: str = "./data/parquet"
    UPLOAD_DIR: str = "./data/uploads"
    
    # ARGO Data Sources
    ARGO_FTP_HOST: str = "ftp.ifremer.fr"
    ARGO_FTP_PATH: str = "/ifremer/argo"
    INCOIS_API_URL: str = "https://incois.gov.in/OON/api"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:8501", "http://localhost:3000"]
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/floatchat.log"
    
    # Performance
    MAX_UPLOAD_SIZE_MB: int = 500
    QUERY_TIMEOUT_SECONDS: int = 30
    CACHE_TTL_SECONDS: int = 3600
    
    # Feature Flags
    ENABLE_ADMIN_PANEL: bool = True
    ENABLE_DATA_DOWNLOAD: bool = True
    ENABLE_3D_VISUALIZATION: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
