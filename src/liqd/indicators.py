"""
Economic indicators catalog for liquidity dashboard.

Defines the 7 key indicators used in the Liquidity Score calculation.
"""

from typing import Dict, Any, Literal

# Type aliases for better type hints
Direction = Literal["+", "-"]
Frequency = Literal["D", "W", "M", "Q"]
FeatureType = Literal["level", "change_3m_pct"]

# Indicator metadata catalog
INDICATORS: Dict[str, Dict[str, Any]] = {
    "M2SL": {
        "id": "M2SL",
        "label": "M2 Money Supply",
        "direction": "+",
        "freq": "M",
        "feature_type": "change_3m_pct",
        "description": "M2 money supply - higher growth is better for liquidity"
    },
    "WRESBAL": {
        "id": "WRESBAL", 
        "label": "Bank Reserves",
        "direction": "+",
        "freq": "W",
        "feature_type": "change_3m_pct",
        "description": "Bank reserves at Federal Reserve - higher growth is better"
    },
    "NFCI": {
        "id": "NFCI",
        "label": "NFCI (inverted)",
        "direction": "+",
        "freq": "W",
        "feature_type": "level",
        "description": "National Financial Conditions Index - inverted (more negative is better)"
    },
    "WDTGAL": {
        "id": "WDTGAL",
        "label": "TGA (Treasury General Account)",
        "direction": "-",
        "freq": "D",
        "feature_type": "change_3m_pct",
        "description": "Treasury General Account - rising drains liquidity"
    },
    "RRPONTSYD": {
        "id": "RRPONTSYD",
        "label": "Reverse Repo",
        "direction": "-",
        "freq": "D",
        "feature_type": "level",
        "description": "Reverse Repurchase Agreements - high levels indicate parked money"
    },
    "TEDRATE": {
        "id": "TEDRATE",
        "label": "TED Spread",
        "direction": "-",
        "freq": "D",
        "feature_type": "level",
        "description": "TED Spread - higher indicates credit stress"
    },
    "BAMLH0A0HYM2": {
        "id": "BAMLH0A0HYM2",
        "label": "High-Yield OAS",
        "direction": "-",
        "freq": "D",
        "feature_type": "level",
        "description": "High-Yield Option-Adjusted Spread - higher indicates credit risk"
    }
}


def get_indicator(series_id: str) -> Dict[str, Any]:
    """
    Get indicator metadata by series ID.
    
    Args:
        series_id: FRED series ID
        
    Returns:
        Dictionary with indicator metadata
        
    Raises:
        KeyError: If series_id is not found
    """
    if series_id not in INDICATORS:
        raise KeyError(f"Indicator {series_id} not found in catalog")
    
    return INDICATORS[series_id]


def get_all_indicators() -> Dict[str, Dict[str, Any]]:
    """
    Get all indicators in the catalog.
    
    Returns:
        Dictionary of all indicators with their metadata
    """
    return INDICATORS.copy()


def get_score_indicators() -> Dict[str, Dict[str, Any]]:
    """
    Get only the indicators that contribute to the Liquidity Score.
    
    Returns:
        Dictionary of score-contributing indicators
    """
    return {k: v for k, v in INDICATORS.items()}


def get_indicator_ids() -> list[str]:
    """
    Get list of all indicator IDs.
    
    Returns:
        List of FRED series IDs
    """
    return list(INDICATORS.keys())


def get_positive_indicators() -> Dict[str, Dict[str, Any]]:
    """
    Get indicators with positive contribution to score.
    
    Returns:
        Dictionary of positive indicators
    """
    return {k: v for k, v in INDICATORS.items() if v["direction"] == "+"}


def get_negative_indicators() -> Dict[str, Dict[str, Any]]:
    """
    Get indicators with negative contribution to score.
    
    Returns:
        Dictionary of negative indicators
    """
    return {k: v for k, v in INDICATORS.items() if v["direction"] == "-"} 