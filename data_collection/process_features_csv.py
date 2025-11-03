"""
Process features.csv file - split by ticker and convert to individual stock CSV files
This handles the consolidated features.csv format
"""
import pandas as pd
import numpy as np
from pathlib import Path
from tqdm import tqdm
import os

def process_features_csv(input_file, output_dir):
    """
    Process consolidated features.csv and split into individual stock files
    """
    print(f"Reading {input_file}...")
    df = pd.read_csv(input_file)
    
    # Clean column names
    df.columns = df.columns.str.strip()
    
    # Map date column
    if 'Date' in df.columns:
        df['date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
    elif 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
    else:
        raise ValueError("No date column found")
    
    # Map ticker column
    if 'ticker' in df.columns:
        ticker_col = 'ticker'
    elif 'Ticker' in df.columns:
        ticker_col = 'Ticker'
    elif 'symbol' in df.columns:
        ticker_col = 'symbol'
    else:
        raise ValueError("No ticker/symbol column found")
    
    # Get unique tickers
    tickers = df[ticker_col].unique()
    print(f"Found {len(tickers)} unique tickers")
    
    # Map price column
    price_col = None
    for col in ['PX_OFFICIAL_CLOSE', 'close', 'Close', 'price', 'Price', 'CLOSE']:
        if col in df.columns:
            price_col = col
            break
    
    if price_col is None:
        raise ValueError("No close/price column found")
    
    # Map volume column
    volume_col = None
    for col in ['PX_VOLUME', 'volume', 'Volume', 'VOLUME', 'vol']:
        if col in df.columns:
            volume_col = col
            break
    
    if volume_col is None:
        print("Warning: No volume column found, setting volume to 0")
        df['volume'] = 0
        volume_col = 'volume'
    
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"\nProcessing and splitting into individual CSV files...")
    successful = 0
    
    for ticker in tqdm(tickers, desc="Processing tickers"):
        # Filter data for this ticker
        ticker_df = df[df[ticker_col] == ticker].copy()
        
        if ticker_df.empty:
            continue
        
        # Create the required columns
        result_df = pd.DataFrame()
        result_df['date'] = ticker_df['date']
        result_df['code'] = ticker  # Use ticker as code
        
        # Use close price for open, high, low if not available
        close_price = ticker_df[price_col]
        result_df['close'] = pd.to_numeric(close_price, errors='coerce')
        
        # If we don't have separate OHLC, use close for all
        if 'open' in ticker_df.columns or 'Open' in ticker_df.columns:
            open_col = 'open' if 'open' in ticker_df.columns else 'Open'
            result_df['open'] = pd.to_numeric(ticker_df[open_col], errors='coerce')
        else:
            result_df['open'] = result_df['close']  # Use close as open
        
        if 'high' in ticker_df.columns or 'High' in ticker_df.columns:
            high_col = 'high' if 'high' in ticker_df.columns else 'High'
            result_df['high'] = pd.to_numeric(ticker_df[high_col], errors='coerce')
        else:
            result_df['high'] = result_df['close'] * 1.01  # Estimate high
        
        if 'low' in ticker_df.columns or 'Low' in ticker_df.columns:
            low_col = 'low' if 'low' in ticker_df.columns else 'Low'
            result_df['low'] = pd.to_numeric(ticker_df[low_col], errors='coerce')
        else:
            result_df['low'] = result_df['close'] * 0.99  # Estimate low
        
        # Volume
        result_df['volume'] = pd.to_numeric(ticker_df[volume_col], errors='coerce').fillna(0)
        
        # Calculate VWAP (Volume Weighted Average Price)
        result_df['amount'] = result_df['close'] * result_df['volume']
        result_df['vwap'] = result_df['amount'] / result_df['volume'].replace(0, np.nan)
        result_df['vwap'] = result_df['vwap'].fillna(result_df['close'])
        result_df = result_df.drop('amount', axis=1)
        
        # Add factor column
        result_df['factor'] = 1.0
        
        # Reorder columns
        result_df = result_df[['date', 'open', 'high', 'low', 'close', 'volume', 'vwap', 'factor', 'code']]
        
        # Remove rows with NaN
        result_df = result_df.dropna()
        
        # Sort by date
        result_df = result_df.sort_values('date')
        
        # Sanitize ticker name (remove any path characters)
        safe_ticker = str(ticker).replace('/', '_').replace('\\', '_').strip()
        
        # Save to CSV
        output_file = output_path / f"{safe_ticker}.csv"
        result_df.to_csv(output_file, index=False)
        successful += 1
    
    print(f"\n✓ Successfully created {successful} stock CSV files in {output_path.absolute()}")
    return successful

if __name__ == "__main__":
    input_file = "AlphaQCM_data/tmp/export/features.csv"
    output_dir = "AlphaQCM_data/tmp/export"
    
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found!")
        exit(1)
    
    count = process_features_csv(input_file, output_dir)
    
    if count > 0:
        print(f"\n✓ Ready to convert to Qlib format!")
        print(f"  Run: python data_collection/convert_local_data.py")
    else:
        print("\n✗ No files were created. Check the input file format.")

