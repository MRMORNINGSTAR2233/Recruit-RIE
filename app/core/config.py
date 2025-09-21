"""
Core configuration and settings for the Ultimate Resume Intelligence Engine.
"""

import os
from pathlib import Path
from typing import List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # Application Info
    app_name: str = Field(default="Ultimate Resume Intelligence Engine", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    reload: bool = Field(default=False, env="RELOAD")
    
    # Database Configuration
    database_path: str = Field(default="resume_intelligence.db", env="DATABASE_PATH")
    
    # ChromaDB Configuration
    chroma_persist_directory: str = Field(default="./chroma_db", env="CHROMA_PERSIST_DIRECTORY")
    
    # Logging Configuration  
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Google Gemini Configuration
    google_api_key: str = Field(default="", env="GOOGLE_API_KEY")
    gemini_model: str = Field(default="gemini-2.0-flash-exp", env="GEMINI_MODEL")
    gemini_temperature: float = Field(default=0.1, env="GEMINI_TEMPERATURE")  # Lower for faster, more focused responses
    gemini_max_tokens: int = Field(default=512, env="GEMINI_MAX_TOKENS")  # Reduced for faster processing
    
    # Groq Configuration (Fast Inference)
    groq_api_key: str = Field(default="", env="GROQ_API_KEY")
    use_groq: bool = Field(default=False, env="USE_GROQ")
    groq_model: str = Field(default="llama-3.1-8b-instant", env="GROQ_MODEL")
    groq_temperature: float = Field(default=0.0, env="GROQ_TEMPERATURE")
    groq_max_tokens: int = Field(default=512, env="GROQ_MAX_TOKENS")
    
    # spaCy Configuration
    spacy_model: str = Field(default="en_core_web_sm", env="SPACY_MODEL")
    
    # CORS Configuration - simplified as strings
    allow_origins_str: str = Field(default="*", env="ALLOW_ORIGINS")
    allow_credentials: bool = Field(default=True, env="ALLOW_CREDENTIALS")
    allow_methods_str: str = Field(default="GET,POST,PUT,DELETE,OPTIONS", env="ALLOW_METHODS")
    allow_headers_str: str = Field(default="*", env="ALLOW_HEADERS")
    
    # File Upload Configuration
    max_upload_size: int = Field(default=10485760, env="MAX_UPLOAD_SIZE")  # 10MB
    allowed_extensions_str: str = Field(default=".pdf,.docx,.txt", env="ALLOWED_EXTENSIONS")
    
    # Resume Processing Configuration
    enable_pii_redaction: bool = Field(default=True, env="ENABLE_PII_REDACTION")
    default_bias_free: bool = Field(default=False, env="DEFAULT_BIAS_FREE")
    
    # Scoring Configuration
    skill_weight: int = Field(default=50, env="SKILL_WEIGHT")
    experience_weight: int = Field(default=30, env="EXPERIENCE_WEIGHT")
    education_weight: int = Field(default=20, env="EDUCATION_WEIGHT")
    
    # Score Thresholds
    high_score_threshold: int = Field(default=80, env="HIGH_SCORE_THRESHOLD")
    medium_score_threshold: int = Field(default=60, env="MEDIUM_SCORE_THRESHOLD")
    
    @property
    def allow_origins(self) -> List[str]:
        """Convert CORS origins string to list."""
        if self.allow_origins_str == "*":
            return ["*"]
        return [origin.strip() for origin in self.allow_origins_str.split(",") if origin.strip()]
    
    @property
    def allow_methods(self) -> List[str]:
        """Convert CORS methods string to list."""
        if self.allow_methods_str == "*":
            return ["*"]
        return [method.strip() for method in self.allow_methods_str.split(",") if method.strip()]
    
    @property
    def allow_headers(self) -> List[str]:
        """Convert CORS headers string to list."""
        if self.allow_headers_str == "*":
            return ["*"]
        return [header.strip() for header in self.allow_headers_str.split(",") if header.strip()]
    
    @property
    def allowed_extensions(self) -> List[str]:
        """Convert file extensions string to list."""
        return [ext.strip() for ext in self.allowed_extensions_str.split(",") if ext.strip()]
    
    # Logging Configuration
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"  # Ignore extra fields from environment
    }

# Create global settings instance
settings = Settings()

# Ensure required directories exist
def ensure_directories():
    """Create necessary directories if they don't exist."""
    directories = [
        settings.chroma_persist_directory,
        "uploads",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

# Validate scoring weights
def validate_scoring_weights():
    """Validate that scoring weights sum to 100."""
    total_weight = settings.skill_weight + settings.experience_weight + settings.education_weight
    if total_weight != 100:
        raise ValueError(f"Scoring weights must sum to 100, got {total_weight}")

# Initialize configuration
ensure_directories()
validate_scoring_weights()