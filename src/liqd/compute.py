"""
Liquidity score computation module.

Handles calculations for percentage changes, z-scores, and the overall liquidity score.
"""

import logging
from typing import Dict, Any, Optional

import numpy as np
import pandas as pd
from scipy import stats

from .indicators import get_indicator, get_score_indicators

# Configure logging
logger = logging.getLogger(__name__)


def latest_point(df: pd.DataFrame) -> Optional[float]:
    """
    Get the latest value from a DataFrame.
    
    Args:
        df: DataFrame with 'date' and 'value' columns
        
    Returns:
        Latest value or None if DataFrame is empty
    """
    if df.empty:
        return None
    
    # Sort by date and get the latest value
    df_sorted = df.sort_values('date', ascending=False)
    return df_sorted.iloc[0]['value']


def pct_change(df: pd.DataFrame, window: int = 1, freq: str = "M") -> Optional[float]:
    """
    Calculate percentage change over a specified window, normalized by frequency.
    
    Args:
        df: DataFrame with 'date' and 'value' columns
        window: Number of periods for the change (default: 1)
        freq: Frequency of the data ('D', 'W', 'M', 'Q')
        
    Returns:
        Percentage change or None if insufficient data
    """
    if df.empty or len(df) < 2:
        return None
    
    # Normalize window by frequency
    normalized_window = _normalize_window(window, freq)
    
    if len(df) < normalized_window + 1:
        logger.warning(f"Insufficient data for {window} period change with frequency {freq}")
        return None
    
    # Sort by date
    df_sorted = df.sort_values('date', ascending=True)
    
    # Get current and historical values
    current_value = df_sorted.iloc[-1]['value']
    historical_value = df_sorted.iloc[-(normalized_window + 1)]['value']
    
    # Handle missing or invalid values
    if pd.isna(current_value) or pd.isna(historical_value) or historical_value == 0:
        return None
    
    # Calculate percentage change
    pct_change = ((current_value - historical_value) / historical_value) * 100
    
    return pct_change


def _normalize_window(window: int, freq: str) -> int:
    """
    Normalize window size based on data frequency.
    
    Args:
        window: Original window size
        freq: Frequency ('D', 'W', 'M', 'Q')
        
    Returns:
        Normalized window size
    """
    if freq == "D":
        return window * 30  # Daily: multiply by ~30 days
    elif freq == "W":
        return window * 4   # Weekly: multiply by 4 weeks
    elif freq == "M":
        return window       # Monthly: use as is
    elif freq == "Q":
        return max(1, window // 3)  # Quarterly: divide by 3, minimum 1
    else:
        logger.warning(f"Unknown frequency {freq}, using window as is")
        return window


def zscore(series: pd.Series, window: int = 252) -> float:
    """
    Calculate z-score of a series using rolling window.
    
    Args:
        series: Pandas Series with numeric values
        window: Rolling window size (default: 252 for daily data)
        
    Returns:
        Z-score of the latest value
    """
    if series.empty or len(series) < 2:
        return 0.0
    
    # Remove NaN values
    clean_series = series.dropna()
    
    if len(clean_series) < 2:
        return 0.0
    
    # Use shorter window if not enough data
    actual_window = min(window, len(clean_series) - 1)
    
    if actual_window < 1:
        return 0.0
    
    # Calculate rolling mean and std
    rolling_mean = clean_series.rolling(window=actual_window, min_periods=1).mean()
    rolling_std = clean_series.rolling(window=actual_window, min_periods=1).std()
    
    # Get latest values
    latest_value = clean_series.iloc[-1]
    latest_mean = rolling_mean.iloc[-1]
    latest_std = rolling_std.iloc[-1]
    
    # Avoid division by zero
    if latest_std == 0:
        return 0.0
    
    # Calculate z-score
    z_score = (latest_value - latest_mean) / latest_std
    
    return z_score


def calculate_liquidity_score(
    indicator_data: Dict[str, pd.DataFrame]
) -> Dict[str, Any]:
    """
    Calculate the overall liquidity score from indicator data.
    
    Args:
        indicator_data: Dictionary mapping indicator IDs to DataFrames
        
    Returns:
        Dictionary with score details and breakdown
    """
    score_indicators = get_score_indicators()
    z_scores = {}
    score_components = {}
    
    for indicator_id, indicator_meta in score_indicators.items():
        if indicator_id not in indicator_data:
            logger.warning(f"Missing data for indicator {indicator_id}")
            z_scores[indicator_id] = 0.0
            continue
        
        df = indicator_data[indicator_id]
        
        # Get the feature value based on feature_type
        feature_type = indicator_meta["feature_type"]
        direction = indicator_meta["direction"]
        
        if feature_type == "level":
            feature_value = latest_point(df)
        elif feature_type == "change_3m_pct":
            freq = indicator_meta["freq"]
            feature_value = pct_change(df, window=3, freq=freq)
        else:
            logger.error(f"Unknown feature_type {feature_type} for {indicator_id}")
            z_scores[indicator_id] = 0.0
            continue
        
        if feature_value is None or pd.isna(feature_value):
            logger.warning(f"No valid feature value for {indicator_id}")
            z_scores[indicator_id] = 0.0
            continue
        
        # Calculate z-score for the feature
        feature_series = pd.Series([feature_value])
        z_score = zscore(feature_series)
        
        # Apply direction (invert if negative)
        if direction == "-":
            z_score = -z_score
        
        # Special handling for NFCI (inverted)
        if indicator_id == "NFCI" and feature_type == "level":
            z_score = -z_score  # NFCI is already inverted in the catalog
        
        z_scores[indicator_id] = z_score
        score_components[indicator_id] = {
            "feature_value": feature_value,
            "z_score": z_score,
            "direction": direction,
            "feature_type": feature_type
        }
    
    # Calculate final score: clip(50 + 10 * Σ z_i, 0, 100)
    total_z_score = sum(z_scores.values())
    raw_score = 50 + 10 * total_z_score
    final_score = np.clip(raw_score, 0, 100)
    
    # Determine traffic light
    if final_score >= 65:
        traffic_light = "🟢"  # Green
    elif final_score >= 50:
        traffic_light = "🟡"  # Yellow
    else:
        traffic_light = "🔴"  # Red
    
    return {
        "score": final_score,
        "raw_score": raw_score,
        "total_z_score": total_z_score,
        "traffic_light": traffic_light,
        "z_scores": z_scores,
        "score_components": score_components
    }


def prepare_dashboard_data(
    indicator_data: Dict[str, pd.DataFrame]
) -> pd.DataFrame:
    """
    Prepare data for dashboard display.
    
    Args:
        indicator_data: Dictionary mapping indicator IDs to DataFrames
        
    Returns:
        DataFrame with columns: indicator, id, value, chg_1m_pct, chg_3m_pct, feature_used, sign, link
    """
    from .indicators import get_all_indicators
    
    dashboard_data = []
    indicators = get_all_indicators()
    
    for indicator_id, indicator_meta in indicators.items():
        if indicator_id not in indicator_data:
            # Add row with NaN values for missing data
            dashboard_data.append({
                "indicator": indicator_meta["label"],
                "id": indicator_id,
                "value": np.nan,
                "chg_1m_pct": np.nan,
                "chg_3m_pct": np.nan,
                "feature_used": indicator_meta["feature_type"],
                "sign": indicator_meta["direction"],
                "link": f"https://fred.stlouisfed.org/series/{indicator_id}"
            })
            continue
        
        df = indicator_data[indicator_id]
        freq = indicator_meta["freq"]
        
        # Get latest value
        latest_val = latest_point(df)
        
        # Calculate percentage changes
        chg_1m = pct_change(df, window=1, freq=freq)
        chg_3m = pct_change(df, window=3, freq=freq)
        
        dashboard_data.append({
            "indicator": indicator_meta["label"],
            "id": indicator_id,
            "value": latest_val,
            "chg_1m_pct": chg_1m,
            "chg_3m_pct": chg_3m,
            "feature_used": indicator_meta["feature_type"],
            "sign": indicator_meta["direction"],
            "link": f"https://fred.stlouisfed.org/series/{indicator_id}"
        })
    
    return pd.DataFrame(dashboard_data) 