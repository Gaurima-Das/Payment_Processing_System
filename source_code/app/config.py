"""Configuration settings for the application."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Authorize.Net Configuration
    authorize_net_api_login_id: str
    authorize_net_transaction_key: str
    authorize_net_environment: Literal["sandbox", "production"] = "sandbox"
    
    # FastAPI Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Streamlit Configuration
    streamlit_port: int = 8501
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )


# Global settings instance
settings = Settings()

