"""
Configuration management for the documentation bot.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration."""
    
    # GitHub Configuration
    GITHUB_TOKEN: Optional[str] = os.getenv('GITHUB_TOKEN')
    WEBHOOK_SECRET: Optional[str] = os.getenv('WEBHOOK_SECRET')
    
    # AI Service Configuration
    AI_API_KEY: Optional[str] = os.getenv('AI_API_KEY')
    AI_MODEL: str = os.getenv('AI_MODEL', 'gpt-4')
    AI_PROVIDER: str = os.getenv('AI_PROVIDER', 'openai').lower()
    
    # Application Configuration
    PORT: int = int(os.getenv('PORT', 5000))
    DEBUG: bool = os.getenv('DEBUG', 'False').lower() == 'true'
    DOCS_PATH: str = os.getenv('DOCS_PATH', './docs')
    
    @classmethod
    def validate(cls):
        """
        Validate configuration.
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        if not cls.GITHUB_TOKEN:
            errors.append("GITHUB_TOKEN is required")
        
        if not cls.AI_API_KEY:
            errors.append("AI_API_KEY is required")
        
        if not cls.WEBHOOK_SECRET:
            errors.append("WEBHOOK_SECRET is recommended for security")
        
        return len(errors) == 0, errors

