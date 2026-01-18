from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Configuration
    app_name: str = "Time Management Tool"
    app_version: str = "1.0.0"
    
    # Database
    database_url: str = "sqlite:///./timemanager.db"
    
    # Work Day Configuration
    work_day_start_hour: int = 9  # Start of work day (9 AM)
    work_day_end_hour: int = 17  # End of work day (5 PM)
    
    # AI Provider Configuration
    ai_provider: str = "github"  # openai, anthropic, or github
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    github_token: str = ""  # GitHub Personal Access Token
    github_model: str = "gpt-4o"  # gpt-4o, gpt-4o-mini, claude-3.5-sonnet, etc.
    
    # CORS - simple string parsing from env
    cors_origins_str: str = "http://localhost:5173,http://localhost:3000,http://localhost:4200"
    
    @property
    def cors_origins(self) -> List[str]:
        """Parse comma-separated CORS origins"""
        return [origin.strip() for origin in self.cors_origins_str.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from .env


settings = Settings()
