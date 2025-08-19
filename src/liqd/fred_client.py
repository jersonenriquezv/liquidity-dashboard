"""
FRED API client module.

Handles HTTP requests to FRED API with timeouts and retries.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import load_settings, fred_base_url

# Configure logging
logger = logging.getLogger(__name__)


class FREDClient:
    """Client for interacting with FRED API."""
    
    def __init__(self, api_key: str):
        """
        Initialize FRED client.
        
        Args:
            api_key: FRED API key
        """
        self.api_key = api_key
        self.base_url = fred_base_url()
        
        # Configure session with retries
        self.session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    def get_latest(self, series_id: str) -> pd.DataFrame:
        """
        Get the latest observation for a FRED series.
        
        Args:
            series_id: FRED series ID
            
        Returns:
            DataFrame with columns: date, value
            
        Raises:
            requests.RequestException: If API request fails
        """
        params = {
            "series_id": series_id,
            "api_key": self.api_key,
            "file_type": "json",
            "limit": 1,
            "sort_order": "desc"
        }
        
        try:
            response = self.session.get(
                self.base_url, 
                params=params, 
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            observations = data.get("observations", [])
            
            if not observations:
                logger.warning(f"No data found for series {series_id}")
                return pd.DataFrame(columns=["date", "value"])
            
            # Convert to DataFrame
            df = pd.DataFrame(observations)
            df["date"] = pd.to_datetime(df["date"])
            df["value"] = pd.to_numeric(df["value"], errors="coerce")
            
            return df[["date", "value"]]
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch latest data for {series_id}: {e}")
            raise
    
    def get_history(
        self, 
        series_id: str, 
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> pd.DataFrame:
        """
        Get historical observations for a FRED series.
        
        Args:
            series_id: FRED series ID
            start_date: Start date for data range (default: 1 year ago)
            end_date: End date for data range (default: today)
            
        Returns:
            DataFrame with columns: date, value
            
        Raises:
            requests.RequestException: If API request fails
        """
        # Set default dates if not provided
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=365)
        
        # Try with date range first
        params = {
            "series_id": series_id,
            "api_key": self.api_key,
            "file_type": "json",
            "observation_start": start_date.strftime("%Y-%m-%d"),
            "observation_end": end_date.strftime("%Y-%m-%d"),
            "sort_order": "asc"
        }
        
        try:
            response = self.session.get(
                self.base_url, 
                params=params, 
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            observations = data.get("observations", [])
            
            if observations:
                # Convert to DataFrame
                df = pd.DataFrame(observations)
                df["date"] = pd.to_datetime(df["date"])
                df["value"] = pd.to_numeric(df["value"], errors="coerce")
                
                return df[["date", "value"]]
            
        except requests.RequestException as e:
            logger.warning(f"Date range query failed for {series_id}: {e}")
        
        # If date range fails, try without date constraints (get all available data)
        logger.info(f"Trying without date constraints for {series_id}")
        params = {
            "series_id": series_id,
            "api_key": self.api_key,
            "file_type": "json",
            "sort_order": "asc"
        }
        
        try:
            response = self.session.get(
                self.base_url, 
                params=params, 
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            observations = data.get("observations", [])
            
            if not observations:
                logger.warning(f"No data found for series {series_id}")
                return pd.DataFrame(columns=["date", "value"])
            
            # Convert to DataFrame
            df = pd.DataFrame(observations)
            df["date"] = pd.to_datetime(df["date"])
            df["value"] = pd.to_numeric(df["value"], errors="coerce")
            
            return df[["date", "value"]]
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch historical data for {series_id}: {e}")
            raise


def create_fred_client() -> FREDClient:
    """
    Create a FRED client instance with loaded settings.
    
    Returns:
        FREDClient: Configured client instance
    """
    settings = load_settings()
    return FREDClient(settings.fred_api_key) 