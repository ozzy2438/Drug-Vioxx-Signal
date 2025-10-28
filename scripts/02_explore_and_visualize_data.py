"""
FAERS Data Exploration and Visualization
Explores 24Q3 data: file inspection, visualizations, data dictionary
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

# Paths
DATA_DIR = Path("data/faers_raw/24Q3/ASCII")
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)

print("=" * 80)
print("FAERS 2024 Q3 DATA EXPLORATION")
print("=" * 80)

# ============================================================================
# PART 1: FILE INSPECTION
# ============================================================================
print("\n" + "=" * 80)
print("PART 1: FILE INSPECTION - Sizes, Columns, Missing Values")
print("=" * 80)

tables = {
    'DEMO': 'Demographics & Administrative',
    'DRUG': 'Drug Information',
    'REAC': 'Adverse Reactions',
    'OUTC': 'Patient Outcomes',
    'RPSR': 'Report Sources',
    'INDI': 'Drug Indications',
    'THER': 'Therapy Dates'
}

file_summary = []

for table_name, description in tables.items():
    file_path = DATA_DIR / f"{table_name}24Q3.txt"

    if not file_path.exists():
        print(f"✗ {table_name}: File not found")
        continue

    # Read file
    try:
        df = pd.read_csv(file_path, sep='$', encoding='utf-8',
                        on_bad_lines='skip', low_memory=False)

        file_size = file_path.stat().st_size / (1024 * 1024)  # MB
        num_rows = len(df)
        num_cols = len(df.columns)
        missing_pct = (df.isnull().sum().sum() / (num_rows * num_cols) * 100)

        print(f"\n{table_name} - {description}")
        print(f"  File Size: {file_size:.1f} MB")
        print(f"  Rows: {num_rows:,}")
        print(f"  Columns: {num_cols}")
        print(f"  Missing Data: {missing_pct:.1f}%")
        print(f"  Columns: {', '.join(df.columns[:8].tolist())}", end='')
        if num_cols > 8:
            print(f" ... (+{num_cols-8} more)")
        else:
            print()

        file_summary.append({
            'Table': table_name,
            'Description': description,
            'Size_MB': file_size,
            'Rows': num_rows,
            'Columns': num_cols,
            'Missing_%': missing_pct
        })

    except Exception as e:
        print(f"✗ {table_name}: Error reading - {str(e)[:50]}")

# Create summary table
summary_df = pd.DataFrame(file_summary)
print("\n" + "=" * 80)
print("SUMMARY TABLE")
print("=" * 80)
print(summary_df.to_string(index=False))

# ============================================================================
# PART 2: DETAILED COLUMN ANALYSIS
# ============================================================================
print("\n" + "=" * 80)
print("PART 2: DETAILED COLUMN ANALYSIS - Missing Values Per Column")
print("=" * 80)

for table_name in ['DEMO', 'DRUG', 'REAC']:
    file_path = DATA_DIR / f"{table_name}24Q3.txt"

    if file_path.exists():
        df = pd.read_csv(file_path, sep='$', encoding='utf-8',
                        on_bad_lines='skip', low_memory=False)

        print(f"\n{table_name} Table - Missing Values:")
        missing = df.isnull().sum()
        missing_pct = (missing / len(df) * 100).round(1)
        missing_df = pd.DataFrame({
            'Column': missing.index,
            'Missing': missing.values,
            'Percent': missing_pct.values
        })
        missing_df = missing_df[missing_df['Missing'] > 0].sort_values('Missing', ascending=False)

        if len(missing_df) > 0:
            print(missing_df.head(10).to_string(index=False))
        else:
            print("  No missing values!")

# ============================================================================
# PART 3: TOP DRUGS AND REACTIONS
# ============================================================================
print("\n" + "=" * 80)
print("PART 3: TOP DRUGS AND ADVERSE REACTIONS")
print("=" * 80)

# Load DRUG data
print("\nLoading DRUG table...")
drug_df = pd.read_csv(DATA_DIR / "DRUG24Q3.txt", sep='$', encoding='utf-8',
                     on_bad_lines='skip', low_memory=False)

# Top 20 drugs
print("\nTOP 20 MOST REPORTED DRUGS:")
drug_counts = drug_df['drugname'].value_counts().head(20)
for i, (drug, count) in enumerate(drug_counts.items(), 1):
    print(f"  {i:2d}. {drug:40s} - {count:6,} reports")

# Load REAC data
print("\nLoading REAC table...")
reac_df = pd.read_csv(DATA_DIR / "REAC24Q3.txt", sep='$', encoding='utf-8',
                     on_bad_lines='skip', low_memory=False)

# Top 20 reactions
print("\nTOP 20 MOST REPORTED ADVERSE REACTIONS:")
reac_counts = reac_df['pt'].value_counts().head(20)
for i, (reaction, count) in enumerate(reac_counts.items(), 1):
    print(f"  {i:2d}. {reaction:40s} - {count:6,} reports")

# ============================================================================
# PART 4: VISUALIZATIONS
# ============================================================================
print("\n" + "=" * 80)
print("PART 4: CREATING VISUALIZATIONS")
print("=" * 80)

# Visualization 1: Top 15 Drugs
print("\n1. Creating bar chart: Top 15 Drugs...")
fig, ax = plt.subplots(figsize=(14, 8))
top_drugs = drug_df['drugname'].value_counts().head(15)
top_drugs.plot(kind='barh', ax=ax, color='steelblue')
ax.set_xlabel('Number of Reports', fontsize=12)
ax.set_ylabel('Drug Name', fontsize=12)
ax.set_title('Top 15 Most Reported Drugs (FAERS 2024 Q3)', fontsize=14, fontweight='bold')
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'top_15_drugs.png', dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {RESULTS_DIR / 'top_15_drugs.png'}")
plt.close()

# Visualization 2: Top 15 Reactions
print("2. Creating bar chart: Top 15 Adverse Reactions...")
fig, ax = plt.subplots(figsize=(14, 8))
top_reac = reac_df['pt'].value_counts().head(15)
top_reac.plot(kind='barh', ax=ax, color='coral')
ax.set_xlabel('Number of Reports', fontsize=12)
ax.set_ylabel('Adverse Reaction', fontsize=12)
ax.set_title('Top 15 Most Reported Adverse Reactions (FAERS 2024 Q3)', fontsize=14, fontweight='bold')
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'top_15_reactions.png', dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {RESULTS_DIR / 'top_15_reactions.png'}")
plt.close()

# Visualization 3: Demographics - Age Distribution
print("3. Creating histogram: Age Distribution...")
demo_df = pd.read_csv(DATA_DIR / "DEMO24Q3.txt", sep='$', encoding='utf-8',
                      on_bad_lines='skip', low_memory=False)

# Convert age to numeric
demo_df['age_num'] = pd.to_numeric(demo_df['age'], errors='coerce')
age_data = demo_df[demo_df['age_num'] < 120]['age_num'].dropna()

fig, ax = plt.subplots(figsize=(12, 6))
ax.hist(age_data, bins=50, color='teal', alpha=0.7, edgecolor='black')
ax.set_xlabel('Age (years)', fontsize=12)
ax.set_ylabel('Number of Reports', fontsize=12)
ax.set_title('Age Distribution of Adverse Event Reports (FAERS 2024 Q3)', fontsize=14, fontweight='bold')
ax.axvline(age_data.median(), color='red', linestyle='--', linewidth=2, label=f'Median: {age_data.median():.1f} years')
ax.legend()
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'age_distribution.png', dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {RESULTS_DIR / 'age_distribution.png'}")
plt.close()

# Visualization 4: Gender Distribution
print("4. Creating pie chart: Gender Distribution...")
gender_counts = demo_df['sex'].value_counts()
fig, ax = plt.subplots(figsize=(10, 8))
colors = ['#ff9999', '#66b3ff', '#99ff99']
ax.pie(gender_counts.values, labels=gender_counts.index, autopct='%1.1f%%',
       startangle=90, colors=colors, textprops={'fontsize': 12})
ax.set_title('Gender Distribution of Reports (FAERS 2024 Q3)', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'gender_distribution.png', dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {RESULTS_DIR / 'gender_distribution.png'}")
plt.close()

# Visualization 5: Heatmap - Missing Data Pattern
print("5. Creating heatmap: Missing Data Pattern...")
missing_matrix = pd.DataFrame()
for table_name in ['DEMO', 'DRUG', 'REAC', 'OUTC']:
    file_path = DATA_DIR / f"{table_name}24Q3.txt"
    if file_path.exists():
        df = pd.read_csv(file_path, sep='$', encoding='utf-8',
                        on_bad_lines='skip', low_memory=False, nrows=10000)
        missing_pct = (df.isnull().sum() / len(df) * 100)
        missing_matrix[table_name] = missing_pct

fig, ax = plt.subplots(figsize=(10, 12))
sns.heatmap(missing_matrix, annot=True, fmt='.1f', cmap='YlOrRd',
            cbar_kws={'label': 'Missing %'}, ax=ax)
ax.set_title('Missing Data Heatmap by Table (FAERS 2024 Q3)', fontsize=14, fontweight='bold')
ax.set_xlabel('Table', fontsize=12)
ax.set_ylabel('Column', fontsize=12)
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'missing_data_heatmap.png', dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {RESULTS_DIR / 'missing_data_heatmap.png'}")
plt.close()

# Visualization 6: Report Sources
print("6. Creating bar chart: Report Sources...")
rpsr_df = pd.read_csv(DATA_DIR / "RPSR24Q3.txt", sep='$', encoding='utf-8',
                      on_bad_lines='skip', low_memory=False)
source_counts = rpsr_df['rpsr_cod'].value_counts()

fig, ax = plt.subplots(figsize=(10, 6))
source_counts.plot(kind='bar', ax=ax, color='purple', alpha=0.7)
ax.set_xlabel('Reporter Type', fontsize=12)
ax.set_ylabel('Number of Reports', fontsize=12)
ax.set_title('Report Sources Distribution (FAERS 2024 Q3)', fontsize=14, fontweight='bold')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'report_sources.png', dpi=300, bbox_inches='tight')
print(f"   ✓ Saved: {RESULTS_DIR / 'report_sources.png'}")
plt.close()

# ============================================================================
# PART 5: DATA DICTIONARY / CHEAT SHEET
# ============================================================================
print("\n" + "=" * 80)
print("PART 5: CREATING DATA DICTIONARY / CHEAT SHEET")
print("=" * 80)

cheat_sheet = """
# FAERS DATA DICTIONARY - QUICK REFERENCE CHEAT SHEET
===============================================================================
Generated from FAERS 2024 Q3 Data
===============================================================================

## TABLE OVERVIEW
---------------------------------------------------------------------------
| Table | Records   | Purpose                    | Key Fields           |
|-------|-----------|----------------------------|----------------------|
| DEMO  | 405,514   | Patient Demographics       | primaryid, age, sex  |
| DRUG  | 1,907,294 | Medications                | drugname, role_cod   |
| REAC  | 1,431,719 | Adverse Reactions          | pt (reaction name)   |
| OUTC  | 288,276   | Patient Outcomes           | outc_cod             |
| RPSR  | 10,088    | Report Sources             | rpsr_cod             |
| INDI  | 1,177,134 | Drug Indications           | indi_pt              |
| THER  | 532,855   | Therapy Dates              | start_dt, end_dt     |
---------------------------------------------------------------------------

## KEY RELATIONSHIPS
---------------------------------------------------------------------------
DEMO (primaryid) connects to ALL other tables
DRUG (primaryid + drug_seq) connects to INDI and THER
---------------------------------------------------------------------------

## DEMO TABLE - Demographics & Administrative
---------------------------------------------------------------------------
Field          | Description                    | Example
---------------|--------------------------------|---------------------------
primaryid      | Unique report ID               | 100138392
caseid         | Case number                    | 10013839
caseversion    | Version number                 | 2
age            | Patient age                    | 37
age_cod        | Age unit (YR/MON/WK/DY)       | YR
sex            | Gender (M/F/UNK)              | M
wt             | Weight                         | 70
reporter_country| ISO country code              | FI (Finland)
event_dt       | Event date (YYYYMMDD)         | 20240726
rept_dt        | Report date                    | 20240726
---------------------------------------------------------------------------

## DRUG TABLE - Medication Information
---------------------------------------------------------------------------
Field          | Description                    | Example
---------------|--------------------------------|---------------------------
primaryid      | Links to DEMO                  | 100138392
drug_seq       | Drug sequence number           | 1
drugname       | Drug name (as reported)        | XOLAIR
prod_ai        | Active ingredient              | OMALIZUMAB
role_cod       | Drug role:                     | PS
               |   PS = Primary Suspect         |
               |   SS = Secondary Suspect       |
               |   C = Concomitant             |
               |   I = Interacting             |
route          | Route of administration        | Subcutaneous
dose_amt       | Dose amount                    | 300
dose_unit      | Dose unit                      | MG
---------------------------------------------------------------------------

## REAC TABLE - Adverse Reactions
---------------------------------------------------------------------------
Field          | Description                    | Example
---------------|--------------------------------|---------------------------
primaryid      | Links to DEMO                  | 100138392
pt             | Preferred Term (MedDRA)        | Renal disorder
               | This is the adverse event name |
---------------------------------------------------------------------------

## OUTC TABLE - Patient Outcomes
---------------------------------------------------------------------------
Field          | Description                    | Meaning
---------------|--------------------------------|---------------------------
primaryid      | Links to DEMO                  | 100138392
outc_cod       | Outcome code:                  |
               |   DE = Death                   | Fatal
               |   LT = Life-Threatening        | Serious
               |   HO = Hospitalization         | Serious
               |   DS = Disability              | Serious
               |   CA = Congenital Anomaly      | Serious
               |   RI = Required Intervention   | Serious
               |   OT = Other                   | Non-serious
---------------------------------------------------------------------------

## RPSR TABLE - Report Sources
---------------------------------------------------------------------------
Field          | Description                    | Meaning
---------------|--------------------------------|---------------------------
primaryid      | Links to DEMO                  | 100138392
rpsr_cod       | Reporter type:                 |
               |   HP = Health Professional     | MD, Pharmacist
               |   CN = Consumer                | Patient
               |   LW = Lawyer                  | Legal
               |   OT = Other                   | Other
---------------------------------------------------------------------------

## INDI TABLE - Drug Indications
---------------------------------------------------------------------------
Field          | Description                    | Example
---------------|--------------------------------|---------------------------
primaryid      | Links to DEMO                  | 100138392
drug_seq       | Links to DRUG                  | 1
indi_pt        | Indication (MedDRA term)       | Asthma
---------------------------------------------------------------------------

## THER TABLE - Therapy Dates
---------------------------------------------------------------------------
Field          | Description                    | Example
---------------|--------------------------------|---------------------------
primaryid      | Links to DEMO                  | 100138392
drug_seq       | Links to DRUG                  | 1
start_dt       | Therapy start date (YYYYMMDD) | 20240101
end_dt         | Therapy end date (YYYYMMDD)   | 20240726
---------------------------------------------------------------------------

## DATA QUALITY NOTES
---------------------------------------------------------------------------
✓ Delimiter: $ (dollar sign)
✓ Encoding: UTF-8
✓ Missing Data: ~15-30% across tables (varies by field)
✓ Duplicates: Use caseid + caseversion, keep latest version
✓ Drug Names: Need standardization (RxNorm)
✓ Dates: Format YYYYMMDD (some may be incomplete: YYYY or YYYYMM)
---------------------------------------------------------------------------

## SIGNAL DETECTION WORKFLOW
---------------------------------------------------------------------------
1. Load DEMO + DRUG + REAC tables
2. Join on primaryid
3. Create drug-event pairs
4. Calculate 2x2 contingency tables:

       Event Y   Event ~Y
   Drug X    a         b
   Drug ~X   c         d

5. Calculate metrics:
   - PRR = (a/(a+b)) / (c/(c+d))
   - ROR = (a*d) / (b*c)
   - 95% CI for ROR

6. Apply signal criteria:
   - ROR lower CI > 1
   - N >= 3 cases
   - PRR >= 2, Chi-square >= 4
---------------------------------------------------------------------------

## TOP INSIGHTS FROM 2024 Q3
---------------------------------------------------------------------------
• Total Reports: 405,514 cases
• Most Reported Drug: [See visualization]
• Most Reported Reaction: [See visualization]
• Median Age: [See age distribution chart]
• Gender Split: [See pie chart]
---------------------------------------------------------------------------

## USAGE TIPS
---------------------------------------------------------------------------
✓ Always deduplicate using: caseid + caseversion (keep max version)
✓ Filter role_cod = 'PS' (Primary Suspect) for signal detection
✓ Check for missing drug names and reactions
✓ Validate signals with clinical knowledge
✓ Consider reporting bias (serious events over-reported)
---------------------------------------------------------------------------

End of Cheat Sheet
"""

# Save cheat sheet
cheat_sheet_path = RESULTS_DIR / "FAERS_DATA_DICTIONARY.txt"
with open(cheat_sheet_path, 'w') as f:
    f.write(cheat_sheet)

print(f"\n✓ Data Dictionary saved: {cheat_sheet_path}")

# Print cheat sheet
print("\n" + cheat_sheet)

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("EXPLORATION COMPLETE!")
print("=" * 80)
print(f"\nGenerated Files:")
print(f"  1. {RESULTS_DIR / 'top_15_drugs.png'}")
print(f"  2. {RESULTS_DIR / 'top_15_reactions.png'}")
print(f"  3. {RESULTS_DIR / 'age_distribution.png'}")
print(f"  4. {RESULTS_DIR / 'gender_distribution.png'}")
print(f"  5. {RESULTS_DIR / 'missing_data_heatmap.png'}")
print(f"  6. {RESULTS_DIR / 'report_sources.png'}")
print(f"  7. {RESULTS_DIR / 'FAERS_DATA_DICTIONARY.txt'}")

print("\n" + "=" * 80)
print("READY FOR SIGNAL DETECTION!")
print("=" * 80)
print("\nWith 405,514 cases, you can now:")
print("  ✓ Calculate PRR and ROR for drug-event pairs")
print("  ✓ Identify potential safety signals")
print("  ✓ Validate with known drug-ADR associations")
print("  ✓ Create interactive dashboards")
print("\n" + "=" * 80)
