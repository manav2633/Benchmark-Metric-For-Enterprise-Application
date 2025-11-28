import os
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

class Config:
    """Application configuration."""
    
    # Example configuration variable
    API_KEY = os.getenv("API_KEY", "default_key")
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    @classmethod
    def get(cls, key: str, default=None):
        """Get a configuration value."""
        return getattr(cls, key, default)
