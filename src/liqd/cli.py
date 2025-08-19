"""
Command line interface for liquidity dashboard.

Provides CLI commands to run the liquidity dashboard and export results.
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import Optional

import pandas as pd
from tabulate import tabulate

from .fred_client import create_fred_client
from .indicators import get_indicator_ids
from .compute import calculate_liquidity_score, prepare_dashboard_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def fetch_all_indicators() -> dict:
    """
    Fetch data for all indicators from FRED.
    
    Returns:
        Dictionary mapping indicator IDs to DataFrames
    """
    client = create_fred_client()
    indicator_ids = get_indicator_ids()
    indicator_data = {}
    
    print(" Fetching indicator data from FRED...")
    
    for indicator_id in indicator_ids:
        try:
            print(f"  Fetching {indicator_id}...")
            # Get 1 year of historical data for calculations
            df = client.get_history(indicator_id)
            if not df.empty:
                indicator_data[indicator_id] = df
                print(f"   {indicator_id}: {len(df)} observations")
            else:
                print(f"   {indicator_id}: No data")
        except Exception as e:
            logger.error(f"Failed to fetch {indicator_id}: {e}")
            print(f"   {indicator_id}: Error - {e}")
    
    return indicator_data


def display_liquidity_score(score_result: dict) -> None:
    """
    Display the liquidity score with traffic light.
    
    Args:
        score_result: Result from calculate_liquidity_score
    """
    score = score_result["score"]
    traffic_light = score_result["traffic_light"]
    total_z_score = score_result["total_z_score"]
    
    print("\n" + "=" * 60)
    print(" LIQUIDITY SCORE")
    print("=" * 60)
    print(f"Score: {score:.2f}/100 {traffic_light}")
    print(f"Total Z-Score: {total_z_score:.4f}")
    
    # Score interpretation
    if score >= 65:
        status = "🟢 GOOD LIQUIDITY"
    elif score >= 50:
        status = "🟡 MODERATE LIQUIDITY"
    else:
        status = "🔴 POOR LIQUIDITY"
    
    print(f"Status: {status}")
    print("=" * 60)


def display_indicator_table(dashboard_df: pd.DataFrame) -> None:
    """
    Display the indicator table using tabulate.
    
    Args:
        dashboard_df: DataFrame with indicator data
    """
    print("\n INDICATOR DASHBOARD")
    print("=" * 100)
    
    # Format the table for display
    display_df = dashboard_df.copy()
    
    # Format numeric columns
    for col in ['value', 'chg_1m_pct', 'chg_3m_pct']:
        if col in display_df.columns:
            display_df[col] = display_df[col].apply(
                lambda x: f"{x:.2f}" if pd.notna(x) else "N/A"
            )
    
    # Select columns for display
    display_columns = ['indicator', 'value', 'chg_1m_pct', 'chg_3m_pct', 'sign']
    display_df = display_df[display_columns]
    
    # Rename columns for better display
    display_df.columns = ['Indicator', 'Latest Value', '1M Change %', '3M Change %', 'Sign']
    
    # Create table
    table = tabulate(
        display_df,
        headers='keys',
        tablefmt='grid',
        showindex=False,
        numalign='right',
        stralign='left'
    )
    
    print(table)
    
    # Show FRED links
    print("\n🔗 FRED Links:")
    for _, row in dashboard_df.iterrows():
        indicator_name = row['indicator']
        link = row['link']
        print(f"  {indicator_name}: {link}")


def export_csv(dashboard_df: pd.DataFrame, filename: str) -> None:
    """
    Export dashboard data to CSV file.
    
    Args:
        dashboard_df: DataFrame with indicator data
        filename: Output CSV filename
    """
    try:
        # Ensure the output directory exists
        output_path = Path(filename)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Export to CSV
        dashboard_df.to_csv(filename, index=False)
        print(f"\n Data exported to: {filename}")
        
    except Exception as e:
        logger.error(f"Failed to export CSV: {e}")
        print(f" Export failed: {e}")


def run_dashboard(export_file: Optional[str] = None) -> None:
    """
    Run the liquidity dashboard.
    
    Args:
        export_file: Optional CSV export filename
    """
    try:
        # Fetch data from FRED
        indicator_data = fetch_all_indicators()
        
        if not indicator_data:
            print(" No indicator data available. Check your FRED API key and internet connection.")
            sys.exit(1)
        
        # Calculate liquidity score
        print("\n Calculating liquidity score...")
        score_result = calculate_liquidity_score(indicator_data)
        
        # Prepare dashboard data
        dashboard_df = prepare_dashboard_data(indicator_data)
        
        # Display results
        display_liquidity_score(score_result)
        display_indicator_table(dashboard_df)
        
        # Export if requested
        if export_file:
            export_csv(dashboard_df, export_file)
        
        print("\n Dashboard completed successfully!")
        
    except Exception as e:
        logger.error(f"Dashboard failed: {e}")
        print(f" Dashboard failed: {e}")
        sys.exit(1)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Liquidity Dashboard CLI - Monitor economic indicators and calculate liquidity scores",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.liqd.cli run                    # Run dashboard
  python -m src.liqd.cli run --export data.csv  # Run and export to CSV
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Run the liquidity dashboard')
    run_parser.add_argument(
        '--export',
        type=str,
        help='Export results to CSV file'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    if args.command == 'run':
        run_dashboard(export_file=args.export)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main() 