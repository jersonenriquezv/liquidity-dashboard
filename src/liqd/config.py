"""
Configuration module for liquidity dashboard.

Handles environment variables and API configuration.
"""

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


@dataclass
class Settings:
    """Application settings loaded from environment variables."""
    
    fred_api_key: str


def load_settings() -> Settings:
    """
    Load application settings from environment variables.
    
    Returns:
        Settings: Application configuration
        
    Raises:
        ValueError: If FRED_API_KEY is not set
    """
    # Load .env file if it exists
    load_dotenv()
    
    # Get FRED API key
    fred_api_key = os.getenv("FRED_API_KEY")
    
    if not fred_api_key or fred_api_key == "your_fred_api_key_here":
        raise ValueError(
            "FRED_API_KEY not found in environment variables. "
            "Please set FRED_API_KEY in your .env file. "
            "Get your API key from: https://fred.stlouisfed.org/docs/api/api_key.html"
        )
    
    return Settings(fred_api_key=fred_api_key)


def fred_base_url() -> str:
    """
    Get the base URL for FRED API series observations endpoint.
    
    Returns:
        str: FRED API base URL for series observations
    """
    return "https://api.stlouisfed.org/fred/series/observations" 