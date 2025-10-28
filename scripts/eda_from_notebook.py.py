#!/usr/bin/env python
# coding: utf-8

# # Exploratory Data Analysis - FAERS 2024 Q3
# 
# **Objective**: Analyze FAERS data quality, completeness, and characteristics before building the cleaning pipeline.
# 
# ## Key Questions:
# 1. How complete is the data? (Missing values)
# 2. What are the demographic distributions? (Age, sex, country)
# 3. What are the most common drugs and adverse events?
# 4. Are there duplicates?
# 5. What data quality issues need to be addressed?
# 
# ---
# 
# **Why This Matters**: In pharmacovigilance, data quality directly impacts signal detection accuracy. Understanding data characteristics before modeling prevents false positives and ensures regulatory compliance.

# In[ ]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)

print("✅ Libraries imported successfully")


# ### Environment Setup
# Using pandas for efficient data manipulation and seaborn for publication-quality visualizations. These are industry standards for pharmaceutical data analysis.

# ## 1. Load FAERS Data Tables
# 
# FAERS data is $-delimited text files. We'll load the 3 main tables:
# - **DEMO**: Demographics (primaryid, age, sex, country)
# - **DRUG**: Drug information (primaryid, drugname, route)
# - **REAC**: Adverse reactions (primaryid, preferred term)
# 
# **Technical Note**: FAERS uses non-standard delimiters ($) and mixed encodings. Proper handling prevents data corruption during ingestion.

# In[ ]:


# Define paths
data_dir = Path('../data/faers_raw/faers_ascii_24Q3/ASCII')

# Check if directory exists
if not data_dir.exists():
    raise FileNotFoundError(f"Data directory not found: {data_dir}")

# List all files
files = sorted(data_dir.glob('*.txt'))
print(f"Found {len(files)} files in {data_dir.name}:\n")
for f in files:
    size_mb = f.stat().st_size / 1_000_000
    print(f"  {f.name:<20} {size_mb:>8.2f} MB")


# **Data Inventory**: FAERS quarterly releases contain 7 tables. File size verification helps identify download issues before processing begins.

# In[ ]:


# Load DEMO table (Demographics)
demo_file = data_dir / 'DEMO24Q3.txt'

print("Loading DEMO table...")
demo = pd.read_csv(
    demo_file,
    delimiter='$',
    encoding='latin-1',
    low_memory=False
)

print(f"✅ DEMO loaded: {len(demo):,} rows, {len(demo.columns)} columns")
print(f"   Memory usage: {demo.memory_usage(deep=True).sum() / 1_000_000:.1f} MB")
demo.head()


# **DEMO Table**: Core demographics table linking all adverse event reports. Memory profiling ensures scalability for multi-quarter analysis.

# In[ ]:


# Load DRUG table
drug_file = data_dir / 'DRUG24Q3.txt'

print("Loading DRUG table...")
drug = pd.read_csv(
    drug_file,
    delimiter='$',
    encoding='latin-1',
    low_memory=False
)

print(f"✅ DRUG loaded: {len(drug):,} rows, {len(drug.columns)} columns")
print(f"   Memory usage: {drug.memory_usage(deep=True).sum() / 1_000_000:.1f} MB")
drug.head()


# **DRUG Table**: One-to-many relationship with DEMO (multiple drugs per report). Drug name standardization will be critical for signal detection algorithms.

# In[ ]:


# Load REAC table (Adverse Reactions)
reac_file = data_dir / 'REAC24Q3.txt'

print("Loading REAC table...")
reac = pd.read_csv(
    reac_file,
    delimiter='$',
    encoding='latin-1',
    low_memory=False
)

print(f"✅ REAC loaded: {len(reac):,} rows, {len(reac.columns)} columns")
print(f"   Memory usage: {reac.memory_usage(deep=True).sum() / 1_000_000:.1f} MB")
reac.head()


# **REAC Table**: MedDRA-coded adverse events. Multiple reactions per report are common in polypharmacy cases.

# ## 2. Data Quality Assessment
# 
# **Approach**: Quantify missing data patterns before imputation decisions. In regulatory settings, missing data handling must be documented and defensible.

# In[ ]:


# DEMO table - Missing values
print("="*60)
print("DEMO TABLE - Data Completeness")
print("="*60)

missing_demo = demo.isnull().sum()
missing_pct = (missing_demo / len(demo) * 100).round(2)

completeness_demo = pd.DataFrame({
    'Column': demo.columns,
    'Missing': missing_demo.values,
    'Missing %': missing_pct.values,
    'Present': len(demo) - missing_demo.values,
    'Present %': (100 - missing_pct.values).round(2)
})

print(completeness_demo.to_string(index=False))
print(f"\nKey columns:")
print(f"  Age present: {completeness_demo[completeness_demo['Column']=='age']['Present %'].values[0]:.1f}%")
print(f"  Sex present: {completeness_demo[completeness_demo['Column']=='sex']['Present %'].values[0]:.1f}%")


# **Insight**: Age and sex completeness determines feasibility of stratified analysis—a requirement for detecting age-specific or sex-specific drug safety signals.

# In[ ]:


# Visualize missing data
fig, ax = plt.subplots(1, 1, figsize=(12, 6))

# Plot missing percentages
missing_cols = completeness_demo[completeness_demo['Missing %'] > 0].sort_values('Missing %', ascending=False)

if len(missing_cols) > 0:
    ax.barh(missing_cols['Column'], missing_cols['Missing %'], color='coral')
    ax.set_xlabel('Missing %', fontsize=12)
    ax.set_title('DEMO Table - Missing Data by Column', fontsize=14, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.show()
else:
    print("✅ No missing values in DEMO table!")


# **Visual QA**: Horizontal bar charts efficiently communicate data quality issues to stakeholders. Missing data patterns may indicate systematic reporting bias.

# In[ ]:


# DRUG table - Missing values
print("="*60)
print("DRUG TABLE - Data Completeness")
print("="*60)

missing_drug = drug.isnull().sum()
missing_pct_drug = (missing_drug / len(drug) * 100).round(2)

completeness_drug = pd.DataFrame({
    'Column': drug.columns,
    'Missing': missing_drug.values,
    'Missing %': missing_pct_drug.values,
    'Present': len(drug) - missing_drug.values,
    'Present %': (100 - missing_pct_drug.values).round(2)
})

print(completeness_drug.to_string(index=False))


# **Critical Fields**: Drug name and route of administration are essential for signal detection. Missing drug names require exclusion or imputation strategies.

# ## 3. Demographic Analysis
# 
# **Purpose**: Understand population characteristics to identify potential confounding factors in disproportionality analysis. Age and sex can significantly modify drug-event associations.

# In[ ]:


# Age distribution
print("="*60)
print("AGE DISTRIBUTION")
print("="*60)

# Filter valid age values
demo_age = demo[demo['age'].notna()].copy()

print(f"\nTotal reports with age: {len(demo_age):,}")
print(f"Age statistics:")
print(demo_age['age'].describe())

# Check age_cod (age units)
if 'age_cod' in demo.columns:
    print(f"\nAge units (age_cod):")
    print(demo['age_cod'].value_counts())


# **Data Heterogeneity**: Age units (years, months, days) require standardization. FAERS includes pediatric and neonatal reports with different unit conventions.

# In[ ]:


# Age distribution plot
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Histogram
axes[0].hist(demo_age['age'], bins=50, edgecolor='black', alpha=0.7, color='steelblue')
axes[0].set_xlabel('Age', fontsize=12)
axes[0].set_ylabel('Frequency', fontsize=12)
axes[0].set_title('Age Distribution (All Reports)', fontsize=13, fontweight='bold')
axes[0].grid(alpha=0.3)

# Box plot
axes[1].boxplot(demo_age['age'], vert=True)
axes[1].set_ylabel('Age', fontsize=12)
axes[1].set_title('Age Distribution (Box Plot)', fontsize=13, fontweight='bold')
axes[1].grid(alpha=0.3)

plt.tight_layout()
plt.show()


# **Distribution Analysis**: Box plots reveal outliers that may represent data entry errors or pediatric cases. Bimodal distributions may indicate distinct reporting populations.

# In[ ]:


# Sex distribution
print("="*60)
print("SEX DISTRIBUTION")
print("="*60)

sex_counts = demo['sex'].value_counts(dropna=False)
print(sex_counts)

# Plot
fig, ax = plt.subplots(figsize=(8, 6))
sex_counts.plot(kind='bar', ax=ax, color=['steelblue', 'coral', 'gray'], edgecolor='black')
ax.set_title('Sex Distribution in FAERS Reports', fontsize=14, fontweight='bold')
ax.set_xlabel('Sex', fontsize=12)
ax.set_ylabel('Count', fontsize=12)
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()


# **Sex-Stratified Signals**: Certain adverse events (e.g., thromboembolism with oral contraceptives) show strong sex-specific patterns. Balanced datasets enable robust stratified analysis.

# In[ ]:


# Reporter country distribution
print("="*60)
print("TOP 20 REPORTER COUNTRIES")
print("="*60)

if 'reporter_country' in demo.columns:
    country_counts = demo['reporter_country'].value_counts().head(20)
    print(country_counts)
    
    # Plot
    fig, ax = plt.subplots(figsize=(12, 6))
    country_counts.plot(kind='barh', ax=ax, color='steelblue', edgecolor='black')
    ax.set_xlabel('Number of Reports', fontsize=12)
    ax.set_ylabel('Country', fontsize=12)
    ax.set_title('Top 20 Reporter Countries', fontsize=14, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.show()


# **Geographic Bias**: Reporting rates vary by country due to differences in healthcare infrastructure and regulatory requirements. This can confound signal detection if not addressed.

# ## 4. Top Drugs Analysis
# 
# **Objective**: Identify high-volume drugs to prioritize signal detection efforts and assess drug name standardization challenges.

# In[ ]:


# Top 30 drugs
print("="*60)
print("TOP 30 DRUGS IN REPORTS")
print("="*60)

if 'drugname' in drug.columns:
    top_drugs = drug['drugname'].value_counts().head(30)
    print(top_drugs)
    
    # Plot
    fig, ax = plt.subplots(figsize=(12, 8))
    top_drugs.plot(kind='barh', ax=ax, color='forestgreen', edgecolor='black')
    ax.set_xlabel('Number of Reports', fontsize=12)
    ax.set_ylabel('Drug Name', fontsize=12)
    ax.set_title('Top 30 Drugs in FAERS Reports', fontsize=14, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.show()


# **High-Volume Drugs**: Commonly reported drugs (e.g., immunosuppressants, anticoagulants) require careful signal interpretation due to indication bias and notoriety effects.

# In[ ]:


# Check drug name variations (case sensitivity)
print("="*60)
print("DRUG NAME STANDARDIZATION ISSUES")
print("="*60)

# Count unique drugs (case-sensitive vs case-insensitive)
unique_drugs_case = drug['drugname'].nunique()
unique_drugs_lower = drug['drugname'].str.lower().nunique()

print(f"Unique drugs (case-sensitive): {unique_drugs_case:,}")
print(f"Unique drugs (lowercase): {unique_drugs_lower:,}")
print(f"Difference: {unique_drugs_case - unique_drugs_lower:,}")
print(f"\n⚠️  {unique_drugs_case - unique_drugs_lower:,} drugs have case variations")


# **Data Standardization**: Case variations inflate unique drug counts and fragment signal detection. RxNorm normalization will resolve synonyms and spelling inconsistencies.

# ## 5. Top Adverse Events
# 
# **Analysis Goal**: Identify commonly reported events to establish baseline frequencies for disproportionality calculations (PRR, ROR).

# In[ ]:


# Top 30 adverse events
print("="*60)
print("TOP 30 ADVERSE EVENTS (MedDRA Preferred Terms)")
print("="*60)

if 'pt' in reac.columns:
    top_events = reac['pt'].value_counts().head(30)
    print(top_events)
    
    # Plot
    fig, ax = plt.subplots(figsize=(12, 8))
    top_events.plot(kind='barh', ax=ax, color='crimson', edgecolor='black')
    ax.set_xlabel('Number of Reports', fontsize=12)
    ax.set_ylabel('Adverse Event (PT)', fontsize=12)
    ax.set_title('Top 30 Adverse Events in FAERS Reports', fontsize=14, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.show()


# **Event Frequency**: Non-specific symptoms (fatigue, nausea) dominate due to polypharmacy and comorbidities. Serious events (death, hospitalization) require higher signal thresholds.

# ## 6. Duplicate Analysis
# 
# **Critical Step**: Duplicates inflate signal strength and violate statistical independence assumptions. FDA's deduplication algorithm uses `caseid` + `caseversion` logic.

# In[ ]:


# Check for duplicate primaryids
print("="*60)
print("DUPLICATE ANALYSIS")
print("="*60)

total_reports = len(demo)
unique_primaryid = demo['primaryid'].nunique()
duplicates = total_reports - unique_primaryid

print(f"Total reports: {total_reports:,}")
print(f"Unique primaryid: {unique_primaryid:,}")
print(f"Duplicates: {duplicates:,}")
print(f"Duplicate rate: {(duplicates / total_reports * 100):.2f}%")

if duplicates > 0:
    print(f"\n⚠️  Found {duplicates:,} duplicate reports - need deduplication!")
else:
    print("\n✅ No duplicate primaryids found")


# **Duplicate Detection**: `primaryid` should be unique per report. Duplicates may arise from follow-up reports or data processing errors.

# In[ ]:


# Check caseid + caseversion for deduplication strategy
if 'caseid' in demo.columns and 'caseversion' in demo.columns:
    print("="*60)
    print("CASEID + CASEVERSION ANALYSIS")
    print("="*60)
    
    # Count unique caseids
    unique_cases = demo['caseid'].nunique()
    print(f"\nUnique cases: {unique_cases:,}")
    
    # Cases with multiple versions
    case_versions = demo.groupby('caseid')['caseversion'].max()
    multi_version = (case_versions > 1).sum()
    
    print(f"Cases with multiple versions: {multi_version:,}")
    print(f"Cases with single version: {len(case_versions) - multi_version:,}")
    print(f"\n⚠️  {multi_version:,} cases need version-based deduplication")


# **Deduplication Strategy**: Retain highest `caseversion` per `caseid` to preserve most recent follow-up information. This aligns with FDA's ICH E2B guidelines.

# ## 7. Data Quality Summary
# 
# **Deliverable**: Executive summary of data quality findings to guide cleaning pipeline development and communicate limitations to stakeholders.

# In[ ]:


print("="*70)
print("                 DATA QUALITY SUMMARY - FAERS 2024 Q3")
print("="*70)

print(f"\n📊 VOLUME")
print(f"  Total adverse event reports: {len(demo):,}")
print(f"  Total drug entries: {len(drug):,}")
print(f"  Total adverse events: {len(reac):,}")

print(f"\n🔍 COMPLETENESS")
age_pct = completeness_demo[completeness_demo['Column']=='age']['Present %'].values[0]
sex_pct = completeness_demo[completeness_demo['Column']=='sex']['Present %'].values[0]
print(f"  Age field: {age_pct:.1f}% complete")
print(f"  Sex field: {sex_pct:.1f}% complete")

print(f"\n🔄 DUPLICATES")
print(f"  Duplicate rate: {(duplicates / total_reports * 100):.2f}%")
if 'caseid' in demo.columns:
    print(f"  Cases needing version-based dedup: {multi_version:,}")

print(f"\n⚠️  DATA QUALITY ISSUES IDENTIFIED")
print(f"  1. Drug name case variations: {unique_drugs_case - unique_drugs_lower:,} drugs affected")
print(f"  2. Duplicate reports: {duplicates:,} duplicates found")
print(f"  3. Missing age data: {100 - age_pct:.1f}% missing")
print(f"  4. Missing sex data: {100 - sex_pct:.1f}% missing")

print(f"\n✅ NEXT STEPS")
print(f"  1. Create deduplication script (caseid + caseversion strategy)")
print(f"  2. Standardize drug names (lowercase, trim whitespace)")
print(f"  3. Handle missing age/sex for stratified analysis")
print(f"  4. Map drug names to RxNorm (Phase 2)")
print(f"  5. Map events to MedDRA SOC hierarchy (Phase 2)")

print("\n" + "="*70)


# **Impact Assessment**: Quantifying data quality issues enables data-driven decisions on cleaning priorities and validates assumptions for statistical modeling.

# ## 8. Export Sample Data for Validation
# 
# Save a small sample to validate with CRESCENDDI dataset
# 
# **Validation Strategy**: Test signal detection pipeline on CRESCENDDI's 10,286 known positive controls before full-scale processing.

# In[ ]:


# Create merged sample for testing signal detection
sample_size = 10000

# Sample random reports
sample_ids = demo['primaryid'].sample(min(sample_size, len(demo)), random_state=42)

# Filter tables
demo_sample = demo[demo['primaryid'].isin(sample_ids)]
drug_sample = drug[drug['primaryid'].isin(sample_ids)]
reac_sample = reac[reac['primaryid'].isin(sample_ids)]

# Save samples
output_dir = Path('../data/faers_processed')
output_dir.mkdir(exist_ok=True)

demo_sample.to_csv(output_dir / 'demo_sample.csv', index=False)
drug_sample.to_csv(output_dir / 'drug_sample.csv', index=False)
reac_sample.to_csv(output_dir / 'reac_sample.csv', index=False)

print(f"✅ Sample data saved to {output_dir}/")
print(f"   - demo_sample.csv: {len(demo_sample):,} rows")
print(f"   - drug_sample.csv: {len(drug_sample):,} rows")
print(f"   - reac_sample.csv: {len(reac_sample):,} rows")


# **Output**: Reproducible sample (random_state=42) for algorithm validation and unit testing. Enables rapid iteration without full dataset reprocessing.

# ---
# 
# ## Key Takeaways for Stakeholders
# 
# **Data Readiness**: This EDA establishes baseline data characteristics and identifies 4 critical quality issues requiring remediation before signal detection.
# 
# **Regulatory Alignment**: Analysis methodology follows FDA's best practices for FAERS data handling and ICH E2B guidelines for duplicate management.
# 
# **Next Phase**: Cleaned data will enable deployment of validated disproportionality algorithms (PRR, ROR, BCPNN) with confidence intervals for regulatory submission.
