"""
FAERS Data Structure Inspector
Analyzes the downloaded FAERS files and displays structure
"""

import os
from pathlib import Path
import pandas as pd
from collections import defaultdict

DATA_DIR = Path("data/faers_raw")


def analyze_quarter(quarter_dir):
    """
    Analyze a single quarter's FAERS data
    """
    print(f"\n{'=' * 70}")
    print(f"Analyzing: {quarter_dir.name}")
    print(f"{'=' * 70}")

    # Find all .txt files
    txt_files = sorted(quarter_dir.glob("*.txt"))

    if not txt_files:
        print("⚠ No .txt files found")
        return

    print(f"\nFound {len(txt_files)} files:")

    file_info = {}

    for txt_file in txt_files:
        # Determine file type (DEMO, DRUG, REAC, etc.)
        filename = txt_file.name.upper()

        if "DEMO" in filename:
            file_type = "DEMO"
        elif "DRUG" in filename:
            file_type = "DRUG"
        elif "REAC" in filename:
            file_type = "REAC"
        elif "OUTC" in filename:
            file_type = "OUTC"
        elif "RPSR" in filename:
            file_type = "RPSR"
        elif "THER" in filename:
            file_type = "THER"
        elif "INDI" in filename:
            file_type = "INDI"
        else:
            file_type = "OTHER"

        # Get file size
        file_size = txt_file.stat().st_size / (1024 * 1024)  # MB

        try:
            # Read first few lines to get column info
            df = pd.read_csv(txt_file, sep="$", nrows=5, encoding="utf-8",
                           on_bad_lines='skip', engine='python')

            num_cols = len(df.columns)
            columns = list(df.columns)

            # Count total rows (approximately)
            with open(txt_file, 'r', encoding='utf-8', errors='ignore') as f:
                num_rows = sum(1 for _ in f) - 1  # Subtract header

            file_info[file_type] = {
                'filename': txt_file.name,
                'size_mb': file_size,
                'rows': num_rows,
                'columns': num_cols,
                'column_names': columns
            }

            print(f"  ✓ {file_type:6s}: {txt_file.name:30s} | "
                  f"{file_size:6.1f} MB | {num_rows:8,} rows | {num_cols:2d} cols")

        except Exception as e:
            print(f"  ✗ {file_type:6s}: {txt_file.name:30s} | Error: {str(e)[:50]}")

    # Display detailed column information
    print(f"\n{'─' * 70}")
    print("COLUMN DETAILS")
    print(f"{'─' * 70}")

    for file_type in ['DEMO', 'DRUG', 'REAC', 'OUTC', 'RPSR', 'THER', 'INDI']:
        if file_type in file_info:
            info = file_info[file_type]
            print(f"\n{file_type} Table ({info['rows']:,} rows):")
            print(f"  Columns: {', '.join(info['column_names'][:10])}")
            if len(info['column_names']) > 10:
                print(f"  ... and {len(info['column_names']) - 10} more")

    return file_info


def main():
    """
    Main function to inspect all downloaded quarters
    """
    print("=" * 70)
    print("FAERS DATA STRUCTURE INSPECTOR")
    print("=" * 70)

    # Find all quarter directories
    quarter_dirs = sorted([d for d in DATA_DIR.iterdir()
                          if d.is_dir() and d.name.startswith(('24', '25'))])

    if not quarter_dirs:
        print(f"\n⚠ No quarter directories found in {DATA_DIR}")
        print("   Run 01_download_faers_data.py first")
        return

    print(f"\nFound {len(quarter_dirs)} quarters:")
    for qd in quarter_dirs:
        print(f"  - {qd.name}")

    all_stats = {}

    for quarter_dir in quarter_dirs:
        file_info = analyze_quarter(quarter_dir)
        all_stats[quarter_dir.name] = file_info

    # Summary statistics
    print(f"\n{'=' * 70}")
    print("SUMMARY STATISTICS")
    print(f"{'=' * 70}")

    total_reports = 0
    for quarter, stats in all_stats.items():
        if stats and 'DEMO' in stats:
            reports = stats['DEMO']['rows']
            total_reports += reports
            print(f"  {quarter}: {reports:,} reports")

    print(f"\n  TOTAL: {total_reports:,} adverse event reports")

    # Data quality indicators
    print(f"\n{'=' * 70}")
    print("DATA QUALITY INDICATORS")
    print(f"{'=' * 70}")

    for quarter, stats in all_stats.items():
        if stats and 'DEMO' in stats and 'DRUG' in stats and 'REAC' in stats:
            demo_rows = stats['DEMO']['rows']
            drug_rows = stats['DRUG']['rows']
            reac_rows = stats['REAC']['rows']

            avg_drugs = drug_rows / demo_rows if demo_rows > 0 else 0
            avg_reactions = reac_rows / demo_rows if demo_rows > 0 else 0

            print(f"\n  {quarter}:")
            print(f"    Average drugs per report: {avg_drugs:.2f}")
            print(f"    Average reactions per report: {avg_reactions:.2f}")

    print(f"\n{'=' * 70}")


if __name__ == "__main__":
    main()
