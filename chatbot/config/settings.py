import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    mistral_api_key: str = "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"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    
    # Database
    database_url: str = "postgresql://floatchat_user:password@localhost:5432/floatchat"
    postgres_user: str = "floatchat_user"
    postgres_password: str = "password"
    postgres_db: str = "floatchat"
    
    # Vector Database
    vector_db_path: str = "./data/vector_db"
    faiss_index_path: str = "./data/faiss_index"
    
    # Data Paths
    argo_data_path: str = "./data/argo"
    processed_data_path: str = "./data/processed"
    
    # Application
    debug: bool = True
    log_level: str = "INFO"
    max_query_results: int = 100
    
    # Streamlit Configuration
    page_title: str = "FloatChat - ARGO Data Explorer"
    page_icon: str = "🌊"
    layout: str = "wide"
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore"
    }

# Create settings instance
settings = Settings()

# Ensure data directories exist
Path(settings.argo_data_path).mkdir(parents=True, exist_ok=True)
Path(settings.processed_data_path).mkdir(parents=True, exist_ok=True)
Path(settings.vector_db_path).mkdir(parents=True, exist_ok=True)
Path(settings.faiss_index_path).mkdir(parents=True, exist_ok=True)