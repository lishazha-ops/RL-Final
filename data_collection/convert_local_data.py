"""
Convert and process locally uploaded CSV files to Qlib format
This script processes CSV files that were uploaded from local machine
"""
import os
import pandas as pd
import numpy as np
from pathlib import Path
from tqdm import tqdm

def process_csv_file(csv_path, ticker=None):
    """
    Process a CSV file to match the expected format.
    Handles various CSV formats and converts them.
    """
    try:
        # Try to read the CSV with different separators
        df = None
        for sep in [',', '\t', ';']:
            try:
                df = pd.read_csv(csv_path, sep=sep)
                break
            except:
                continue
        
        if df is None or df.empty:
            return None
        
        # Get ticker from filename if not provided
        if ticker is None:
            ticker = Path(csv_path).stem
        
        # Normalize column names (lowercase, strip whitespace)
        df.columns = df.columns.str.lower().str.strip()
        
        # Try to identify date column
        date_col = None
        for col in ['date', 'time', 'timestamp', 'datetime', 'day']:
            if col in df.columns:
                date_col = col
                break
        
        if date_col is None:
            # Assume first column is date
            date_col = df.columns[0]
            df.rename(columns={date_col: 'date'}, inplace=True)
        
        # Convert date column to datetime
        df['date'] = pd.to_datetime(df['date'])
        df['date'] = df['date'].dt.strftime('%Y-%m-%d')
        
        # Map common column names to expected format
        column_mapping = {
            'open': 'open',
            'o': 'open',
            'opening': 'open',
            'high': 'high',
            'h': 'high',
            'highest': 'high',
            'low': 'low',
            'l': 'low',
            'lowest': 'low',
            'close': 'close',
            'c': 'close',
            'closing': 'close',
            'price': 'close',
            'adj close': 'close',
            'adj_close': 'close',
            'volume': 'volume',
            'v': 'volume',
            'vol': 'volume',
        }
        
        # Rename columns
        for old_name, new_name in column_mapping.items():
            if old_name in df.columns and new_name not in df.columns:
                df.rename(columns={old_name: new_name}, inplace=True)
        
        # Ensure we have required columns
        required_cols = ['date', 'open', 'high', 'low', 'close', 'volume']
        missing = [col for col in required_cols if col not in df.columns]
        
        if missing:
            print(f"  Warning: Missing columns in {Path(csv_path).name}: {missing}")
            # Try to fill missing columns
            if 'close' in df.columns:
                if 'open' not in df.columns:
                    df['open'] = df['close']
                if 'high' not in df.columns:
                    df['high'] = df['close']
                if 'low' not in df.columns:
                    df['low'] = df['close']
            if 'volume' not in df.columns:
                df['volume'] = 0
        
        # Calculate VWAP (Volume Weighted Average Price)
        if 'vwap' not in df.columns:
            df['amount'] = df['close'] * df['volume']
            df['vwap'] = df['amount'] / df['volume'].replace(0, np.nan)
            df['vwap'] = df['vwap'].fillna(df['close'])
            df = df.drop('amount', axis=1)
        
        # Add factor column (adjustment factor)
        if 'factor' not in df.columns:
            df['factor'] = 1.0
        
        # Add code column
        df['code'] = ticker
        
        # Select and order columns
        final_cols = ['date', 'open', 'high', 'low', 'close', 'volume', 'vwap', 'factor', 'code']
        df = df[final_cols]
        
        # Ensure numeric types
        numeric_cols = ['open', 'high', 'low', 'close', 'volume', 'vwap', 'factor']
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Remove rows with NaN values
        df = df.dropna()
        
        return df
    
    except Exception as e:
        print(f"  Error processing {Path(csv_path).name}: {e}")
        return None

def convert_local_data_to_qlib(export_dir, qlib_dir):
    """
    Convert all CSV files in export_dir to Qlib format
    """
    export_path = Path(export_dir)
    qlib_path = Path(qlib_dir)
    
    if not export_path.exists():
        print(f"Export directory does not exist: {export_path}")
        return
    
    # Find all CSV files (exclude features.csv)
    csv_files = [f for f in export_path.glob("*.csv") if f.name != "features.csv"]
    
    if not csv_files:
        print(f"No CSV files found in {export_path}")
        return
    
    print(f"Found {len(csv_files)} CSV files")
    print(f"Processing and converting to Qlib format...")
    
    # Process each CSV file
    processed = []
    for csv_file in tqdm(csv_files, desc="Processing CSVs"):
        ticker = csv_file.stem
        df = process_csv_file(csv_file, ticker)
        
        if df is not None and not df.empty:
            # Ensure 'date' column exists and is first
            if 'date' not in df.columns:
                print(f"  Warning: {ticker}.csv missing 'date' column, skipping")
                continue
            # Save processed CSV (overwrite original)
            # Make sure date is first column
            cols = ['date'] + [c for c in df.columns if c != 'date']
            df = df[cols]
            df.to_csv(csv_file, index=False)
            processed.append(ticker)
    
    print(f"\n✓ Successfully processed {len(processed)}/{len(csv_files)} files")
    
    if len(processed) > 0:
        # Convert to Qlib format
        print(f"\nConverting to Qlib format...")
        from qlib_dump_bin import DumpDataAll
        
        dump = DumpDataAll(
            csv_path=str(export_path),
            qlib_dir=str(qlib_path),
            max_workers=10,
            exclude_fields="date,code",
            symbol_field_name="code",
            date_field_name="date"
        )
        dump.dump()
        
        # Create calendar file for future dates
        calendar_file = qlib_path / "calendars" / "day.txt"
        future_calendar_file = qlib_path / "calendars" / "day_future.txt"
        if calendar_file.exists():
            import shutil
            shutil.copy(calendar_file, future_calendar_file)
            print(f"Created future calendar file: {future_calendar_file}")
        
        print(f"\n✓ Conversion complete!")
        print(f"  - CSV files: {export_path.absolute()}")
        print(f"  - Qlib data: {qlib_path.absolute()}")

if __name__ == "__main__":
    export_dir = "AlphaQCM_data/tmp/export"
    qlib_dir = "AlphaQCM_data/qlib_data/cn_data_rolling"
    
    print(f"Converting local data from {export_dir} to Qlib format...")
    convert_local_data_to_qlib(export_dir, qlib_dir)

