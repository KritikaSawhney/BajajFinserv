import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings(BaseSettings):
    """Application configuration settings"""
    
    # API Security
    API_KEY: str = "hackrx_secret_token_2024"
    
    # OpenAI Configuration
    OPENAI_API_KEY: str
    
    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'

# Global settings instance
settings = Settings()
