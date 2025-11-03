"""
Convert already-processed CSV files (from process_features_csv.py) to Qlib format
These CSV files already have the correct format, so we skip processing
"""
from pathlib import Path
from qlib_dump_bin import DumpDataAll

def convert_to_qlib(export_dir, qlib_dir):
    """
    Convert CSV files that are already in the correct format to Qlib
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
    
    print(f"Found {len(csv_files)} CSV files ready for conversion")
    print(f"Converting to Qlib format...")
    
    # Convert directly to Qlib format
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
    qlib_dir = "AlphaQCM_data/qlib_data/us_stocks"  # US stocks directory
    
    convert_to_qlib(export_dir, qlib_dir)

