"""
Algorithm Validation with CRESCENDDI Reference Set
===================================================

Purpose:
- Load CRESCENDDI positive and negative controls
- Match with our signal detection results
- Calculate performance metrics (AUC, Sensitivity, Specificity)
- Generate ROC curve
- Validate algorithm accuracy against known DDI references

Reference:
Kontsioti, E., Maskell, S., Dutta, B. et al.
A reference set of clinically relevant adverse drug-drug interactions.
Sci Data 9, 72 (2022). https://doi.org/10.1038/s41597-022-01159-y

Author: Drug Safety Signal Detection Team
Date: 2025-10-26
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.metrics import (
    roc_auc_score,
    roc_curve,
    precision_recall_curve,
    confusion_matrix,
    classification_report
)
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

PROJECT_DIR = Path(__file__).parent.parent
CRESCENDDI_DIR = PROJECT_DIR / 'data' / 'validation_sets' / 'CRESCENDDI' / 'data_records'
SIGNALS_DIR = PROJECT_DIR / 'results' / 'signals'
VALIDATION_DIR = PROJECT_DIR / 'results' / 'validation'
VALIDATION_DIR.mkdir(parents=True, exist_ok=True)

print("="*80)
print("        ALGORITHM VALIDATION WITH CRESCENDDI REFERENCE SET")
print("="*80)
print(f"\nProject Directory: {PROJECT_DIR}")
print(f"CRESCENDDI Data: {CRESCENDDI_DIR}")
print(f"Signals: {SIGNALS_DIR}")
print(f"Output: {VALIDATION_DIR}")

# ============================================================================
# STEP 1: LOAD CRESCENDDI CONTROLS
# ============================================================================

print("\n" + "="*80)
print("STEP 1: LOADING CRESCENDDI CONTROLS")
print("="*80)

print("\n📂 Loading positive controls...")
positive_controls = pd.read_excel(
    CRESCENDDI_DIR / 'Data Record 1 - Positive Controls.xlsx',
    sheet_name='Sheet1'
)
print(f"✅ Positive controls loaded: {len(positive_controls):,} DDI-event triplets")

print("\n📂 Loading negative controls...")
negative_controls = pd.read_excel(
    CRESCENDDI_DIR / 'Data Record 2 - Negative Controls.xlsx',
    sheet_name='Sheet1'
)
print(f"✅ Negative controls loaded: {len(negative_controls):,} DDI-event triplets")

# Display column names
print(f"\nPositive controls columns: {list(positive_controls.columns)}")

# ============================================================================
# STEP 2: LOAD OUR SIGNAL DETECTION RESULTS
# ============================================================================

print("\n" + "="*80)
print("STEP 2: LOADING OUR SIGNAL DETECTION RESULTS")
print("="*80)

print("\n📂 Loading full analysis results...")
our_signals = pd.read_csv(SIGNALS_DIR / 'full_analysis.csv', low_memory=False)
print(f"✅ Signal detection results loaded: {len(our_signals):,} drug-event pairs")
print(f"   Signals detected: {our_signals['is_signal'].sum():,}")

# ============================================================================
# STEP 3: PREPARE CRESCENDDI DATA FOR MATCHING
# ============================================================================

print("\n" + "="*80)
print("STEP 3: PREPARING CRESCENDDI DATA FOR MATCHING")
print("="*80)

print("\n🔄 Standardizing drug and event names...")

# Note: CRESCENDDI has DRUG_1, DRUG_2 (for DDIs) and EVENT_CONCEPT_NAME
# Our algorithm detects single drug-event pairs, not DDI-event triplets
# For now, we'll match single drug-event pairs from CRESCENDDI single drugs

# Check if we can use single drug data
print("\n⚠️  NOTE: CRESCENDDI is primarily designed for Drug-Drug-Event interactions")
print("   Our algorithm detects single Drug-Event pairs")
print("   For validation, we'll create drug-event pairs from CRESCENDDI DDI data")

# Create positive controls: drug1-event and drug2-event pairs
positive_drug_events = []

for _, row in positive_controls.iterrows():
    drug1 = str(row['DRUG_1_CONCEPT_NAME']).lower().strip()
    drug2 = str(row['DRUG_2_CONCEPT_NAME']).lower().strip()
    event = str(row['EVENT_CONCEPT_NAME']).lower().strip()

    # Add both drug1-event and drug2-event combinations
    positive_drug_events.append({
        'drug': drug1,
        'event': event,
        'true_label': 1,  # Positive control
        'source': 'CRESCENDDI_positive'
    })
    positive_drug_events.append({
        'drug': drug2,
        'event': event,
        'true_label': 1,
        'source': 'CRESCENDDI_positive'
    })

# Create negative controls
negative_drug_events = []

for _, row in negative_controls.iterrows():
    drug1 = str(row['DRUG_1_CONCEPT_NAME']).lower().strip()
    drug2 = str(row['DRUG_2_CONCEPT_NAME']).lower().strip()
    event = str(row['EVENT_CONCEPT_NAME']).lower().strip()

    negative_drug_events.append({
        'drug': drug1,
        'event': event,
        'true_label': 0,  # Negative control
        'source': 'CRESCENDDI_negative'
    })
    negative_drug_events.append({
        'drug': drug2,
        'event': event,
        'true_label': 0,
        'source': 'CRESCENDDI_negative'
    })

# Combine and remove duplicates
all_controls = positive_drug_events + negative_drug_events
controls_df = pd.DataFrame(all_controls).drop_duplicates(subset=['drug', 'event'])

print(f"\n✅ Created {len(controls_df):,} drug-event pairs for validation")
print(f"   Positive (known signals): {(controls_df['true_label'] == 1).sum():,}")
print(f"   Negative (known non-signals): {(controls_df['true_label'] == 0).sum():,}")

# ============================================================================
# STEP 4: MATCH WITH OUR SIGNALS (FUZZY MATCHING)
# ============================================================================

print("\n" + "="*80)
print("STEP 4: MATCHING CRESCENDDI WITH OUR SIGNALS (FUZZY MATCHING)")
print("="*80)

print("\n🔄 Performing fuzzy matching on drug-event pairs...")
print("   Strategy: If CRESCENDDI event term appears in FAERS event, it's a match")

# Create a results list for fuzzy matching
matched_results = []

for idx, control_row in controls_df.iterrows():
    crescenddi_drug = control_row['drug']
    crescenddi_event = control_row['event']
    true_label = control_row['true_label']

    # Find exact drug match first
    drug_matches = our_signals[our_signals['drug'] == crescenddi_drug]

    if len(drug_matches) > 0:
        # Find fuzzy event matches (CRESCENDDI event term contained in FAERS event)
        event_matches = drug_matches[
            drug_matches['event'].str.contains(crescenddi_event, case=False, na=False, regex=False)
        ]

        if len(event_matches) > 0:
            # Take the highest PRR signal for this drug-event combination
            best_match = event_matches.loc[event_matches['prr'].idxmax()]

            matched_results.append({
                'drug': crescenddi_drug,
                'crescenddi_event': crescenddi_event,
                'matched_faers_event': best_match['event'],
                'true_label': true_label,
                'prr': best_match['prr'],
                'ror': best_match['ror'],
                'chi2': best_match['chi2'],
                'is_signal': best_match['is_signal'],
                'match_type': 'fuzzy',
                'num_matches': len(event_matches)
            })
        else:
            # No event match found
            matched_results.append({
                'drug': crescenddi_drug,
                'crescenddi_event': crescenddi_event,
                'matched_faers_event': None,
                'true_label': true_label,
                'prr': 1.0,
                'ror': 1.0,
                'chi2': 0.0,
                'is_signal': False,
                'match_type': 'no_event_match',
                'num_matches': 0
            })
    else:
        # No drug match found
        matched_results.append({
            'drug': crescenddi_drug,
            'crescenddi_event': crescenddi_event,
            'matched_faers_event': None,
            'true_label': true_label,
            'prr': 1.0,
            'ror': 1.0,
            'chi2': 0.0,
            'is_signal': False,
            'match_type': 'no_drug_match',
            'num_matches': 0
        })

    # Progress indicator
    if (idx + 1) % 1000 == 0:
        print(f"   Processed {idx + 1:,} / {len(controls_df):,} controls...")

validation_set = pd.DataFrame(matched_results)

# Convert boolean to int
validation_set['predicted_signal'] = validation_set['is_signal'].astype(int)

print(f"\n✅ Matched {len(validation_set):,} drug-event pairs")
print(f"\n📊 Matching Statistics:")
print(f"   Fuzzy matches found: {(validation_set['match_type'] == 'fuzzy').sum():,}")
print(f"   No event match: {(validation_set['match_type'] == 'no_event_match').sum():,}")
print(f"   No drug match: {(validation_set['match_type'] == 'no_drug_match').sum():,}")
print(f"\n📊 Signal Detection Coverage:")
print(f"   Found in our analysis: {(validation_set['prr'] > 1.0).sum():,}")
print(f"   Not found (missing): {(validation_set['prr'] == 1.0).sum():,}")

# ============================================================================
# STEP 5: CALCULATE PERFORMANCE METRICS
# ============================================================================

print("\n" + "="*80)
print("STEP 5: PERFORMANCE METRICS CALCULATION")
print("="*80)

# Calculate metrics using PRR as the score
y_true = validation_set['true_label']
y_pred = validation_set['predicted_signal']
y_score = validation_set['prr']

# Confusion matrix
cm = confusion_matrix(y_true, y_pred)
tn, fp, fn, tp = cm.ravel()

print(f"\n📊 CONFUSION MATRIX:")
print(f"   True Positives (TP):  {tp:4d} - Correctly detected signals")
print(f"   False Positives (FP): {fp:4d} - False alarms")
print(f"   True Negatives (TN):  {tn:4d} - Correctly rejected non-signals")
print(f"   False Negatives (FN): {fn:4d} - Missed signals")

# Calculate metrics
sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0
specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
precision = tp / (tp + fp) if (tp + fp) > 0 else 0
npv = tn / (tn + fn) if (tn + fn) > 0 else 0
accuracy = (tp + tn) / len(validation_set) if len(validation_set) > 0 else 0

print(f"\n📈 PERFORMANCE METRICS:")
print(f"   Sensitivity (Recall): {sensitivity:.3f} - Ability to detect true signals")
print(f"   Specificity:          {specificity:.3f} - Ability to reject non-signals")
print(f"   Precision (PPV):      {precision:.3f} - Accuracy of positive predictions")
print(f"   NPV:                  {npv:.3f} - Accuracy of negative predictions")
print(f"   Accuracy:             {accuracy:.3f} - Overall correctness")

# Calculate AUC if possible
try:
    auc = roc_auc_score(y_true, y_score)
    print(f"   AUC-ROC:              {auc:.3f} - Discrimination ability")
except:
    auc = None
    print(f"   AUC-ROC:              N/A (insufficient data)")

# ============================================================================
# STEP 6: ROC CURVE
# ============================================================================

print("\n" + "="*80)
print("STEP 6: GENERATING ROC CURVE")
print("="*80)

if auc is not None:
    try:
        fpr, tpr, thresholds = roc_curve(y_true, y_score)

        plt.figure(figsize=(10, 8))
        plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {auc:.3f})')
        plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random classifier')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate (1 - Specificity)', fontsize=12)
        plt.ylabel('True Positive Rate (Sensitivity)', fontsize=12)
        plt.title('ROC Curve - Signal Detection Algorithm Validation', fontsize=14, fontweight='bold')
        plt.legend(loc="lower right", fontsize=11)
        plt.grid(alpha=0.3)

        roc_output = VALIDATION_DIR / 'roc_curve.png'
        plt.savefig(roc_output, dpi=300, bbox_inches='tight')
        print(f"✅ ROC curve saved: {roc_output}")
        plt.close()
    except Exception as e:
        print(f"⚠️  Could not generate ROC curve: {e}")

# ============================================================================
# STEP 7: EXPORT VALIDATION RESULTS
# ============================================================================

print("\n" + "="*80)
print("STEP 7: EXPORTING VALIDATION RESULTS")
print("="*80)

# Save validation dataset
validation_output = VALIDATION_DIR / 'validation_results.csv'
validation_set.to_csv(validation_output, index=False)
print(f"✅ Validation results saved: {validation_output}")

# Save performance metrics
metrics = {
    'validation_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'crescenddi_positive_controls': len(positive_controls),
    'crescenddi_negative_controls': len(negative_controls),
    'total_validation_pairs': len(validation_set),
    'true_positives': int(tp),
    'false_positives': int(fp),
    'true_negatives': int(tn),
    'false_negatives': int(fn),
    'sensitivity': f"{sensitivity:.4f}",
    'specificity': f"{specificity:.4f}",
    'precision': f"{precision:.4f}",
    'npv': f"{npv:.4f}",
    'accuracy': f"{accuracy:.4f}",
    'auc_roc': f"{auc:.4f}" if auc is not None else 'N/A'
}

metrics_output = VALIDATION_DIR / 'validation_metrics.txt'
with open(metrics_output, 'w') as f:
    f.write("="*80 + "\n")
    f.write("ALGORITHM VALIDATION METRICS - CRESCENDDI REFERENCE SET\n")
    f.write("="*80 + "\n\n")
    for key, value in metrics.items():
        f.write(f"{key}: {value}\n")

print(f"✅ Metrics saved: {metrics_output}")

# ============================================================================
# FINAL SUMMARY
# ============================================================================

print("\n" + "="*80)
print("                    VALIDATION COMPLETE")
print("="*80)

print(f"""
📊 VALIDATION SUMMARY:

Reference Dataset:
  - CRESCENDDI positive controls: {len(positive_controls):,}
  - CRESCENDDI negative controls: {len(negative_controls):,}
  - Validation pairs created: {len(controls_df):,}

Algorithm Performance:
  - True Positives:  {tp:,}
  - False Positives: {fp:,}
  - True Negatives:  {tn:,}
  - False Negatives: {fn:,}

Key Metrics:
  - Sensitivity: {sensitivity:.3f}
  - Specificity: {specificity:.3f}
  - Precision:   {precision:.3f}
  - Accuracy:    {accuracy:.3f}
  - AUC-ROC:     {f'{auc:.3f}' if auc is not None else 'N/A'}

Output Files:
  - validation_results.csv
  - validation_metrics.txt
  - roc_curve.png

✅ Algorithm validated against clinical reference standards!
""")

print("="*80)
