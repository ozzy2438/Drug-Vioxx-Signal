"""
FAERS Data Cleaning and Deduplication Script
============================================

Purpose:
- Load all 14 FAERS quarters (2022Q1 - 2025Q2)
- Deduplicate using caseid + caseversion strategy (FDA best practice)
- Standardize drug names (lowercase, strip whitespace)
- Export cleaned data for signal detection

Author: Drug Safety Signal Detection Team
Date: 2025-10-26
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

# Define quarters to process
QUARTERS = [
    '2022q1', '2022q2', '2022q3', '2022q4',
    '2023q1', '2023q2', '2023q3', '2023q4',
    '2024q1', '2024q2', '24Q3', '24Q4',
    '25Q1', '25Q2'
]

# Paths
PROJECT_DIR = Path(__file__).parent.parent
DATA_RAW = PROJECT_DIR / 'data' / 'faers_raw'
DATA_PROCESSED = PROJECT_DIR / 'data' / 'faers_processed'
DATA_PROCESSED.mkdir(exist_ok=True)

print("="*80)
print("        FAERS DATA CLEANING & DEDUPLICATION PIPELINE")
print("="*80)
print(f"\nProject Directory: {PROJECT_DIR}")
print(f"Raw Data: {DATA_RAW}")
print(f"Output: {DATA_PROCESSED}")
print(f"\nQuarters to process: {len(QUARTERS)}")

# ============================================================================
# STEP 1: LOAD ALL QUARTERS
# ============================================================================

def load_quarter(quarter: str, table: str) -> pd.DataFrame:
    """
    Load a specific table from a quarter

    Args:
        quarter: Quarter identifier (e.g., '2022q1', '24Q3')
        table: Table name ('DEMO', 'DRUG', 'REAC')

    Returns:
        DataFrame or None if file not found
    """
    # Construct file path
    quarter_dir = DATA_RAW / quarter / 'ASCII'

    # Handle different naming conventions
    if quarter in ['24Q3', '24Q4', '25Q1', '25Q2']:
        file_name = f"{table}{quarter}.txt"
    else:
        file_name = f"{table}{quarter.upper()}.txt"

    file_path = quarter_dir / file_name

    if not file_path.exists():
        print(f"  ⚠️  File not found: {file_path}")
        return None

    try:
        df = pd.read_csv(
            file_path,
            delimiter='$',
            encoding='latin-1',
            low_memory=False
        )
        # Add quarter column for tracking
        df['quarter'] = quarter
        return df
    except Exception as e:
        print(f"  ❌ Error loading {file_path}: {e}")
        return None


print("\n" + "="*80)
print("STEP 1: LOADING ALL QUARTERS")
print("="*80)

# Load DEMO tables
print("\n📊 Loading DEMO tables...")
demo_list = []
for quarter in QUARTERS:
    print(f"  Loading {quarter}...", end=" ")
    df = load_quarter(quarter, 'DEMO')
    if df is not None:
        demo_list.append(df)
        print(f"✅ {len(df):,} rows")
    else:
        print("❌ Failed")

demo_all = pd.concat(demo_list, ignore_index=True)
print(f"\n✅ DEMO: {len(demo_all):,} total rows from {len(demo_list)} quarters")

# Load DRUG tables
print("\n💊 Loading DRUG tables...")
drug_list = []
for quarter in QUARTERS:
    print(f"  Loading {quarter}...", end=" ")
    df = load_quarter(quarter, 'DRUG')
    if df is not None:
        drug_list.append(df)
        print(f"✅ {len(df):,} rows")
    else:
        print("❌ Failed")

drug_all = pd.concat(drug_list, ignore_index=True)
print(f"\n✅ DRUG: {len(drug_all):,} total rows from {len(drug_list)} quarters")

# Load REAC tables
print("\n⚠️  Loading REAC tables...")
reac_list = []
for quarter in QUARTERS:
    print(f"  Loading {quarter}...", end=" ")
    df = load_quarter(quarter, 'REAC')
    if df is not None:
        reac_list.append(df)
        print(f"✅ {len(df):,} rows")
    else:
        print("❌ Failed")

reac_all = pd.concat(reac_list, ignore_index=True)
print(f"\n✅ REAC: {len(reac_all):,} total rows from {len(reac_list)} quarters")

# ============================================================================
# STEP 2: DEDUPLICATION (CASEID + CASEVERSION STRATEGY)
# ============================================================================

print("\n" + "="*80)
print("STEP 2: DEDUPLICATION (FDA ICH E2B GUIDELINES)")
print("="*80)

print("\n📋 Before deduplication:")
print(f"  Total reports: {len(demo_all):,}")
print(f"  Unique primaryid: {demo_all['primaryid'].nunique():,}")
print(f"  Unique caseid: {demo_all['caseid'].nunique():,}")

# FDA Strategy: Keep highest caseversion per caseid
print("\n🔄 Applying caseid + caseversion deduplication...")

# Find max version per caseid
demo_deduplicated = demo_all.sort_values('caseversion').groupby('caseid').tail(1)

print(f"\n✅ After deduplication:")
print(f"  Unique reports: {len(demo_deduplicated):,}")
print(f"  Removed: {len(demo_all) - len(demo_deduplicated):,} duplicate cases")
print(f"  Deduplication rate: {((len(demo_all) - len(demo_deduplicated)) / len(demo_all) * 100):.2f}%")

# Filter DRUG and REAC tables to match deduplicated reports
valid_primaryids = set(demo_deduplicated['primaryid'])

print("\n🔄 Filtering DRUG and REAC tables...")
drug_deduplicated = drug_all[drug_all['primaryid'].isin(valid_primaryids)]
reac_deduplicated = reac_all[reac_all['primaryid'].isin(valid_primaryids)]

print(f"  DRUG: {len(drug_all):,} → {len(drug_deduplicated):,} rows")
print(f"  REAC: {len(reac_all):,} → {len(reac_deduplicated):,} rows")

# ============================================================================
# STEP 3: DRUG NAME STANDARDIZATION
# ============================================================================

print("\n" + "="*80)
print("STEP 3: DRUG NAME STANDARDIZATION")
print("="*80)

print("\n📊 Before standardization:")
print(f"  Unique drug names: {drug_deduplicated['drugname'].nunique():,}")

# Standardize drug names
print("\n🔄 Applying standardization (lowercase + strip)...")
drug_deduplicated['drugname_clean'] = (
    drug_deduplicated['drugname']
    .str.lower()
    .str.strip()
)

print(f"\n✅ After standardization:")
print(f"  Unique drug names: {drug_deduplicated['drugname_clean'].nunique():,}")
print(f"  Reduced by: {drug_deduplicated['drugname'].nunique() - drug_deduplicated['drugname_clean'].nunique():,} duplicate variations")

# ============================================================================
# STEP 4: DATA QUALITY CHECKS
# ============================================================================

print("\n" + "="*80)
print("STEP 4: DATA QUALITY CHECKS")
print("="*80)

print("\n📊 Missing Data Analysis:")
print("\nDEMO table:")
for col in ['age', 'sex', 'reporter_country']:
    if col in demo_deduplicated.columns:
        missing_pct = (demo_deduplicated[col].isnull().sum() / len(demo_deduplicated) * 100)
        print(f"  {col:<20} {100-missing_pct:>6.2f}% complete ({missing_pct:>6.2f}% missing)")

print("\nDRUG table:")
missing_pct = (drug_deduplicated['drugname'].isnull().sum() / len(drug_deduplicated) * 100)
print(f"  drugname             {100-missing_pct:>6.2f}% complete ({missing_pct:>6.2f}% missing)")

print("\nREAC table:")
missing_pct = (reac_deduplicated['pt'].isnull().sum() / len(reac_deduplicated) * 100)
print(f"  pt (adverse event)   {100-missing_pct:>6.2f}% complete ({missing_pct:>6.2f}% missing)")

# ============================================================================
# STEP 5: EXPORT CLEANED DATA
# ============================================================================

print("\n" + "="*80)
print("STEP 5: EXPORT CLEANED DATA")
print("="*80)

print("\n💾 Saving cleaned data...")

# Save as CSV
demo_output = DATA_PROCESSED / 'demo_clean.csv'
drug_output = DATA_PROCESSED / 'drug_clean.csv'
reac_output = DATA_PROCESSED / 'reac_clean.csv'

demo_deduplicated.to_csv(demo_output, index=False)
drug_deduplicated.to_csv(drug_output, index=False)
reac_deduplicated.to_csv(reac_output, index=False)

print(f"✅ demo_clean.csv: {len(demo_deduplicated):,} rows ({demo_output.stat().st_size / 1_000_000:.1f} MB)")
print(f"✅ drug_clean.csv: {len(drug_deduplicated):,} rows ({drug_output.stat().st_size / 1_000_000:.1f} MB)")
print(f"✅ reac_clean.csv: {len(reac_deduplicated):,} rows ({reac_output.stat().st_size / 1_000_000:.1f} MB)")

# Save metadata
metadata = {
    'processing_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'quarters_processed': len(demo_list),
    'quarter_list': QUARTERS,
    'total_reports_raw': len(demo_all),
    'total_reports_clean': len(demo_deduplicated),
    'deduplication_rate': f"{((len(demo_all) - len(demo_deduplicated)) / len(demo_all) * 100):.2f}%",
    'unique_drugs': int(drug_deduplicated['drugname_clean'].nunique()),
    'unique_events': int(reac_deduplicated['pt'].nunique())
}

metadata_output = DATA_PROCESSED / 'cleaning_metadata.txt'
with open(metadata_output, 'w') as f:
    for key, value in metadata.items():
        f.write(f"{key}: {value}\n")

print(f"\n✅ Metadata saved: {metadata_output}")

# ============================================================================
# FINAL SUMMARY
# ============================================================================

print("\n" + "="*80)
print("                    CLEANING PIPELINE COMPLETE")
print("="*80)

print(f"""
📊 SUMMARY STATISTICS:

Input Data:
  - Quarters processed: {len(demo_list)}
  - Raw reports: {len(demo_all):,}
  - Raw drug entries: {len(drug_all):,}
  - Raw adverse events: {len(reac_all):,}

Cleaned Data:
  - Unique reports: {len(demo_deduplicated):,}
  - Drug entries: {len(drug_deduplicated):,}
  - Adverse events: {len(reac_deduplicated):,}
  - Unique drugs: {drug_deduplicated['drugname_clean'].nunique():,}
  - Unique adverse events: {reac_deduplicated['pt'].nunique():,}

Output Files:
  - {demo_output.name}
  - {drug_output.name}
  - {reac_output.name}
  - {metadata_output.name}

✅ Ready for signal detection analysis!
""")

print("="*80)
