"""
FAERS Signal Detection - PRR & ROR Algorithm
============================================

Purpose:
- Calculate PRR (Proportional Reporting Ratio) for all drug-event pairs
- Calculate ROR (Reporting Odds Ratio) with 95% CI
- Apply FDA signal criteria (PRR ≥ 2, χ² ≥ 4, N ≥ 3)
- Export top signals for pharmacovigilance review

Methodology:
- 2x2 Contingency Table approach
- Chi-square test for statistical significance
- Conservative thresholds to minimize false positives

Author: Drug Safety Signal Detection Team
Date: 2025-10-26
"""

import pandas as pd
import numpy as np
from pathlib import Path
from scipy.stats import chi2_contingency
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

PROJECT_DIR = Path(__file__).parent.parent
DATA_PROCESSED = PROJECT_DIR / 'data' / 'faers_processed'
RESULTS_DIR = PROJECT_DIR / 'results' / 'signals'
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Signal detection criteria (FDA/EMA standards)
MIN_CASES = 3           # Minimum number of reports for a signal
PRR_THRESHOLD = 2.0     # PRR threshold for signal detection
CHI2_THRESHOLD = 4.0    # Chi-square threshold (p < 0.05)

print("="*80)
print("        FAERS SIGNAL DETECTION - PRR & ROR ALGORITHM")
print("="*80)
print(f"\nProject Directory: {PROJECT_DIR}")
print(f"Input Data: {DATA_PROCESSED}")
print(f"Output: {RESULTS_DIR}")
print(f"\nSignal Criteria:")
print(f"  - Minimum cases (N): {MIN_CASES}")
print(f"  - PRR threshold: {PRR_THRESHOLD}")
print(f"  - Chi-square threshold: {CHI2_THRESHOLD}")

# ============================================================================
# STEP 1: LOAD CLEANED DATA
# ============================================================================

print("\n" + "="*80)
print("STEP 1: LOADING CLEANED DATA")
print("="*80)

print("\n📂 Loading cleaned FAERS tables...")

demo = pd.read_csv(DATA_PROCESSED / 'demo_clean.csv', low_memory=False)
drug = pd.read_csv(DATA_PROCESSED / 'drug_clean.csv', low_memory=False)
reac = pd.read_csv(DATA_PROCESSED / 'reac_clean.csv', low_memory=False)

print(f"✅ DEMO: {len(demo):,} reports")
print(f"✅ DRUG: {len(drug):,} drug entries")
print(f"✅ REAC: {len(reac):,} adverse events")

# ============================================================================
# STEP 2: CREATE DRUG-EVENT PAIRS
# ============================================================================

print("\n" + "="*80)
print("STEP 2: CREATING DRUG-EVENT PAIRS")
print("="*80)

print("\n🔄 Merging DRUG and REAC tables on primaryid...")

# Create drug-event pairs
drug_event = drug[['primaryid', 'drugname_clean']].merge(
    reac[['primaryid', 'pt']],
    on='primaryid',
    how='inner'
)

print(f"✅ Created {len(drug_event):,} drug-event pairs")
print(f"   Unique drugs: {drug_event['drugname_clean'].nunique():,}")
print(f"   Unique events: {drug_event['pt'].nunique():,}")

# Group by drug-event to get counts
print("\n🔄 Counting drug-event combinations...")
drug_event_counts = (
    drug_event.groupby(['drugname_clean', 'pt'])
    .size()
    .reset_index(name='count')
)

print(f"✅ Found {len(drug_event_counts):,} unique drug-event combinations")
print(f"   Applying minimum case filter (N ≥ {MIN_CASES})...")

# Filter by minimum cases
drug_event_counts = drug_event_counts[drug_event_counts['count'] >= MIN_CASES]

print(f"✅ {len(drug_event_counts):,} combinations with N ≥ {MIN_CASES}")

# ============================================================================
# STEP 3: BUILD 2x2 CONTINGENCY TABLES
# ============================================================================

print("\n" + "="*80)
print("STEP 3: BUILDING 2x2 CONTINGENCY TABLES")
print("="*80)

print("\n📊 Calculating marginal totals...")

# Total number of unique reports
N_total = len(demo)
print(f"   Total reports (N): {N_total:,}")

# Count reports per drug
drug_totals = drug.groupby('drugname_clean')['primaryid'].nunique().to_dict()

# Count reports per event
event_totals = reac.groupby('pt')['primaryid'].nunique().to_dict()

print(f"   Unique drugs: {len(drug_totals):,}")
print(f"   Unique events: {len(event_totals):,}")

print("\n🔄 Building contingency tables for each drug-event pair...")

# Calculate 2x2 table components for all pairs
results = []

for idx, row in drug_event_counts.iterrows():
    drug_name = row['drugname_clean']
    event = row['pt']
    a = row['count']  # Reports with drug X and event Y

    # Get marginal totals
    drug_total = drug_totals.get(drug_name, 0)
    event_total = event_totals.get(event, 0)

    # Calculate 2x2 table
    # a = drug + event
    # b = drug + no event
    # c = no drug + event
    # d = no drug + no event

    b = drug_total - a
    c = event_total - a
    d = N_total - drug_total - event_total + a

    # Avoid division by zero
    if b <= 0 or c <= 0 or d <= 0:
        continue

    # Calculate PRR
    prr = (a / (a + b)) / (c / (c + d))

    # Calculate ROR
    ror = (a * d) / (b * c)

    # Calculate ROR 95% CI
    se_log_ror = np.sqrt(1/a + 1/b + 1/c + 1/d)
    ror_lower_ci = np.exp(np.log(ror) - 1.96 * se_log_ror)
    ror_upper_ci = np.exp(np.log(ror) + 1.96 * se_log_ror)

    # Chi-square test
    contingency_table = np.array([[a, b], [c, d]])
    try:
        chi2, p_value, _, _ = chi2_contingency(contingency_table, correction=False)
    except:
        chi2 = 0
        p_value = 1.0

    # Signal flag (FDA criteria)
    is_signal = (prr >= PRR_THRESHOLD) and (chi2 >= CHI2_THRESHOLD) and (a >= MIN_CASES)

    results.append({
        'drug': drug_name,
        'event': event,
        'count': a,
        'drug_total': drug_total,
        'event_total': event_total,
        'prr': prr,
        'ror': ror,
        'ror_lower_ci': ror_lower_ci,
        'ror_upper_ci': ror_upper_ci,
        'chi2': chi2,
        'p_value': p_value,
        'is_signal': is_signal
    })

    # Progress indicator
    if (idx + 1) % 50000 == 0:
        print(f"   Processed {idx + 1:,} / {len(drug_event_counts):,} pairs...")

# Create results dataframe
signals_df = pd.DataFrame(results)

print(f"\n✅ Calculated statistics for {len(signals_df):,} drug-event pairs")

# ============================================================================
# STEP 4: IDENTIFY SIGNALS
# ============================================================================

print("\n" + "="*80)
print("STEP 4: SIGNAL DETECTION RESULTS")
print("="*80)

# Filter for signals
signals_detected = signals_df[signals_df['is_signal']].copy()

# Sort by PRR descending
signals_detected = signals_detected.sort_values('prr', ascending=False)

print(f"\n🚨 SIGNALS DETECTED: {len(signals_detected):,}")
print(f"\nCriteria Applied:")
print(f"  ✓ PRR ≥ {PRR_THRESHOLD}")
print(f"  ✓ Chi-square ≥ {CHI2_THRESHOLD}")
print(f"  ✓ N ≥ {MIN_CASES}")

print(f"\n📊 Signal Statistics:")
print(f"  Total drug-event pairs analyzed: {len(signals_df):,}")
print(f"  Signals detected: {len(signals_detected):,}")
print(f"  Signal rate: {(len(signals_detected) / len(signals_df) * 100):.2f}%")

# ============================================================================
# STEP 5: TOP SIGNALS ANALYSIS
# ============================================================================

print("\n" + "="*80)
print("STEP 5: TOP SIGNALS ANALYSIS")
print("="*80)

# Top 20 signals by PRR
print("\n🔥 TOP 20 SIGNALS BY PRR:")
print("="*80)
top_20 = signals_detected.head(20)

for idx, row in top_20.iterrows():
    print(f"\n{idx+1}. {row['drug'].upper()} → {row['event']}")
    print(f"   Cases: {row['count']:.0f}")
    print(f"   PRR: {row['prr']:.2f}")
    print(f"   ROR: {row['ror']:.2f} (95% CI: {row['ror_lower_ci']:.2f} - {row['ror_upper_ci']:.2f})")
    print(f"   Chi²: {row['chi2']:.2f} (p={row['p_value']:.4f})")

# ============================================================================
# STEP 6: EXPORT RESULTS
# ============================================================================

print("\n" + "="*80)
print("STEP 6: EXPORTING RESULTS")
print("="*80)

print("\n💾 Saving signal detection results...")

# Export all signals
signals_output = RESULTS_DIR / 'all_signals.csv'
signals_detected.to_csv(signals_output, index=False)
print(f"✅ All signals: {signals_output} ({len(signals_detected):,} signals)")

# Export top 100 signals
top_100_output = RESULTS_DIR / 'top_100_signals.csv'
signals_detected.head(100).to_csv(top_100_output, index=False)
print(f"✅ Top 100 signals: {top_100_output}")

# Export full analysis (including non-signals)
full_output = RESULTS_DIR / 'full_analysis.csv'
signals_df.to_csv(full_output, index=False)
print(f"✅ Full analysis: {full_output} ({len(signals_df):,} pairs)")

# Summary statistics
summary = {
    'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'total_reports': N_total,
    'unique_drugs': len(drug_totals),
    'unique_events': len(event_totals),
    'drug_event_pairs_analyzed': len(signals_df),
    'signals_detected': len(signals_detected),
    'signal_rate_pct': f"{(len(signals_detected) / len(signals_df) * 100):.2f}",
    'min_cases': MIN_CASES,
    'prr_threshold': PRR_THRESHOLD,
    'chi2_threshold': CHI2_THRESHOLD,
    'top_signal_drug': signals_detected.iloc[0]['drug'] if len(signals_detected) > 0 else 'N/A',
    'top_signal_event': signals_detected.iloc[0]['event'] if len(signals_detected) > 0 else 'N/A',
    'top_signal_prr': f"{signals_detected.iloc[0]['prr']:.2f}" if len(signals_detected) > 0 else 'N/A'
}

summary_output = RESULTS_DIR / 'signal_detection_summary.txt'
with open(summary_output, 'w') as f:
    f.write("="*80 + "\n")
    f.write("FAERS SIGNAL DETECTION SUMMARY\n")
    f.write("="*80 + "\n\n")
    for key, value in summary.items():
        f.write(f"{key}: {value}\n")

print(f"✅ Summary: {summary_output}")

# ============================================================================
# STEP 7: HIGH-PRIORITY SIGNALS
# ============================================================================

print("\n" + "="*80)
print("STEP 7: HIGH-PRIORITY SIGNALS (FOR IMMEDIATE REVIEW)")
print("="*80)

# Filter high-priority: PRR > 10, N > 10
high_priority = signals_detected[
    (signals_detected['prr'] > 10) &
    (signals_detected['count'] > 10)
].copy()

print(f"\n⚠️  HIGH-PRIORITY SIGNALS: {len(high_priority):,}")
print(f"   Criteria: PRR > 10 AND N > 10")

if len(high_priority) > 0:
    print(f"\n🚨 TOP 10 HIGH-PRIORITY SIGNALS:")
    print("="*80)

    for idx, row in high_priority.head(10).iterrows():
        print(f"\n{idx+1}. {row['drug'].upper()} → {row['event']}")
        print(f"   Cases: {row['count']:.0f} | PRR: {row['prr']:.2f} | ROR: {row['ror']:.2f}")
        print(f"   95% CI: [{row['ror_lower_ci']:.2f} - {row['ror_upper_ci']:.2f}]")

    # Export high-priority signals
    high_priority_output = RESULTS_DIR / 'high_priority_signals.csv'
    high_priority.to_csv(high_priority_output, index=False)
    print(f"\n✅ High-priority signals exported: {high_priority_output}")

# ============================================================================
# FINAL SUMMARY
# ============================================================================

print("\n" + "="*80)
print("                    SIGNAL DETECTION COMPLETE")
print("="*80)

print(f"""
📊 ANALYSIS SUMMARY:

Input Data:
  - Total reports: {N_total:,}
  - Unique drugs: {len(drug_totals):,}
  - Unique adverse events: {len(event_totals):,}
  - Drug-event pairs: {len(signals_df):,}

Signal Detection Results:
  - Signals detected: {len(signals_detected):,}
  - Signal rate: {(len(signals_detected) / len(signals_df) * 100):.2f}%
  - High-priority signals: {len(high_priority):,}

Top Signal:
  - Drug: {signals_detected.iloc[0]['drug'] if len(signals_detected) > 0 else 'N/A'}
  - Event: {signals_detected.iloc[0]['event'] if len(signals_detected) > 0 else 'N/A'}
  - PRR: {signals_detected.iloc[0]['prr']:.2f if len(signals_detected) > 0 else 'N/A'}

Output Files:
  - all_signals.csv ({len(signals_detected):,} signals)
  - top_100_signals.csv
  - high_priority_signals.csv ({len(high_priority):,} signals)
  - full_analysis.csv ({len(signals_df):,} pairs)
  - signal_detection_summary.txt

✅ Ready for pharmacovigilance review!
""")

print("="*80)
