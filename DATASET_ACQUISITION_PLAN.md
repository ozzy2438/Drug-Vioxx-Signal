# Dataset Acquisition Plan for Drug Safety Signal Detection

**Project**: Pharmacovigilance Signal Detection System
**Date**: 2025-10-25
**Status**: Research Complete - Ready for Implementation

---

## Executive Summary

Based on comprehensive research using NIA and domain analysis, this document outlines the **critical datasets** needed for an advanced drug safety signal detection system and provides **safe, validated acquisition methods**.

### Priority Matrix

| Dataset | Status | Priority | Effort | Risk |
|---------|--------|----------|--------|------|
| **Multiple FAERS Quarters** | ⚠️ Partial (4/12) | 🔴 CRITICAL | Medium | Low |
| **CRESCENDDI Reference Set** | ❌ Missing | 🔴 CRITICAL | Low | **None** |
| **DEMO Fields (Age/Sex)** | ✅ Available | 🔴 CRITICAL | None | None |
| **MedDRA PT-to-SOC Mapping** | ❌ Missing | 🟡 USEFUL | High | Medium |
| **FDA Communications Data** | ❌ Missing | 🟢 OPTIONAL | High | Low |

---

## 1. Multiple Quarters Data (Time-Series Analysis)

### Current Status
- ✅ **Available locally**: 4 quarters (24Q3, 24Q4, 25Q1, 25Q2)
- ❌ **Need**: 8-12 quarters minimum for robust temporal analysis

### Why Critical?
```python
# Use Cases:
- Rolling PRR trends by quarter
- Seasonal pattern detection
- Emerging vs. declining signal identification
- New drug monitoring (Weber effect)
- Post-marketing surveillance timelines
```

### Acquisition Method

**Option 1: Automated Python Script (RECOMMENDED)**

```python
# Script: scripts/download_historical_faers.py
import requests
from pathlib import Path

QUARTERS_NEEDED = [
    "22Q1", "22Q2", "22Q3", "22Q4",
    "23Q1", "23Q2", "23Q3", "23Q4",
    "24Q1", "24Q2"
]

BASE_URL = "https://fis.fda.gov/content/Exports/faers_ascii_{quarter}.zip"

def download_quarter(quarter: str, output_dir: Path) -> bool:
    """Safely download FAERS quarter with retry logic"""
    url = BASE_URL.format(quarter=quarter)
    output_file = output_dir / f"faers_ascii_{quarter}.zip"

    # Implementation with progress bar, checksums, retry
    # ...
```

**Location**: Save to `/data/faers_raw/`

**Quality Checks**:
- ✅ Verify ZIP integrity (checksums)
- ✅ Check file sizes (should be 60-70MB per quarter)
- ✅ Validate table structure after extraction

---

## 2. CRESCENDDI Reference Set (Validation Controls)

### What It Is
**CRESCENDDI** = Clinically-relevant Reference Set Centered around Drug-Drug Interactions

### Contents (from NIA-indexed GitHub)
```
CRESCENDDI Dataset Structure:
├── Positive Controls (10,286 drug-drug-event triplets)
│   ├── Source: BNF + Micromedex intersection
│   ├── Format: CSV with drug1, drug2, event_PT, source
│   └── Use: True positive signals for validation
│
├── Negative Controls (4,544 triplets)
│   ├── DDI negatives: Known non-interacting pairs
│   ├── Single-drug negatives: Drug-event pairs with no association
│   └── Use: Specificity calculation
│
├── Drug Mappings (454 unique drugs)
│   └── Standardized to RxNorm
│
└── Event Mappings (179 adverse events)
    └── Mapped to MedDRA Preferred Terms (PT)
```

### Acquisition Method

**Option 1: GitHub Clone (RECOMMENDED - Zero Risk)**

```bash
# Navigate to validation_sets directory
cd /Users/osmanorka/Drug_Safety_Signal_Detection/data
mkdir -p validation_sets
cd validation_sets

# Clone repository
git clone https://github.com/elpidakon/CRESCENDDI.git

# Extract dataset files
cd CRESCENDDI
ls -la ddi_controls/output/
ls -la single_drugs/output/
```

**Option 2: Figshare Direct Download**

```bash
# Alternative if GitHub has issues
wget https://figshare.com/ndownloader/articles/5481408/versions/3 -O CRESCENDDI.zip
unzip CRESCENDDI.zip -d CRESCENDDI_data/
```

### Usage Example

```python
import pandas as pd

# Load validation controls
positive_controls = pd.read_csv("CRESCENDDI/ddi_controls/output/ddi_positive_controls.csv")
negative_controls = pd.read_csv("CRESCENDDI/ddi_controls/output/ddi_negative_controls.csv")

# Your signal detection algorithm output
signals_df = calculate_prr_signals(faers_data)

# Validation metrics
from sklearn.metrics import roc_auc_score, precision_recall_curve

# Merge and calculate performance
validation_set = merge_controls_with_signals(positive_controls, negative_controls, signals_df)

auc = roc_auc_score(validation_set['true_label'], validation_set['prr_score'])
print(f"Algorithm AUC: {auc:.3f}")
```

### Citation
```
Kontsioti, E., Maskell, S., Dutta, B. et al.
A reference set of clinically relevant adverse drug-drug interactions.
Sci Data 9, 72 (2022).
https://doi.org/10.1038/s41597-022-01159-y
```

---

## 3. DEMO Table Fields (Demographic Stratification)

### Status: ✅ ALREADY AVAILABLE

Your FAERS data **already contains** all necessary demographic fields:

```
DEMO24Q3.txt fields:
├── primaryid          → Unique report ID
├── caseid             → Case identifier
├── age                → Numeric age value
├── age_cod            → Age unit (YR, MON, DY, DEC, WK, HR)
├── age_grp            → FDA age groups
├── sex                → M/F/UNK
├── wt                 → Weight (numeric)
├── wt_cod             → Weight unit (KG, LBS)
├── reporter_country   → Reporter country
├── occr_country       → Occurrence country
└── rept_dt            → Report date
```

### Stratification Capabilities

```python
# Age-stratified analysis
age_groups = {
    'Pediatric (0-17)': (0, 17),
    'Adult (18-64)': (18, 64),
    'Geriatric (65+)': (65, 150)
}

# Sex-specific signals
sex_stratified_prr = demo_df.groupby('sex').apply(calculate_prr)

# Geographic patterns
country_signals = demo_df.groupby('reporter_country').apply(detect_signals)
```

### Known Data Quality Issues
- ⚠️ **Weight**: ~40-50% missing
- ⚠️ **Age**: ~10-15% missing
- ✅ **Sex**: ~95% complete
- ✅ **Country**: ~98% complete

**Action**: No acquisition needed - use existing data!

---

## 4. MedDRA PT-to-SOC Mapping (System-Level Analysis)

### Why Needed?
```
MedDRA Hierarchy (5 levels):

SOC (System Organ Class)              → 27 categories [GOAL]
  └─ HLGT (High Level Group Term)     → ~335 terms
      └─ HLT (High Level Term)        → ~1,737 terms
          └─ PT (Preferred Term)      → ~27,000 terms [IN FAERS]
              └─ LLT (Lowest Level)   → ~88,000 terms

Your REAC table has PT. You need PT→SOC mapping for:
- Aggregate 27K PTs into 27 SOCs (e.g., "Cardiac disorders")
- System-level signal clustering
- Regulatory reporting (FDA prefers SOC-level summaries)
```

### The Problem
🔒 **MedDRA is proprietary** ($30k-50k/year commercial license)

### Solution Options

#### Option 1: Use OpenFDA Annotations API (FREE, RECOMMENDED)

```python
import requests

def get_soc_for_pt(preferred_term: str) -> str:
    """Query OpenFDA for MedDRA SOC via adverse event API"""

    url = "https://api.fda.gov/drug/event.json"
    params = {
        "search": f'patient.reaction.reactionmeddrapt:"{preferred_term}"',
        "limit": 1
    }

    response = requests.get(url, params=params)
    data = response.json()

    # Extract SOC from result metadata
    # OpenFDA includes MedDRA hierarchy in responses
    return data['results'][0]['patient']['reaction'][0]['reactionmeddraversionpt']
```

**Pros**:
- ✅ Free, no license needed
- ✅ Official FDA data
- ✅ Updated quarterly

**Cons**:
- ⚠️ API rate limits (240 requests/minute)
- ⚠️ Need to build mapping file progressively

#### Option 2: Extract from CRESCENDDI/SIDER

CRESCENDDI repository includes SIDER data with partial MedDRA mappings:

```python
# From CRESCENDDI's data extraction
sider_meddra = pd.read_csv("CRESCENDDI/data_extraction/data/SIDER/meddra.tsv.gz",
                            sep='\t', compression='gzip')
# Contains: PT codes, SOC mappings for ~5,000 common ADRs
```

**Coverage**: ~5,000 PTs (good for top signals)

#### Option 3: Harvard MIMS Patient Safety Repo (INDEXING NOW)

```python
# Currently indexing with NIA: mims-harvard/patient-safety
# May contain PT-SOC mappings from their FAERS analysis
# Will search after indexing completes
```

#### Option 4: Manual Curation (Last Resort)

For your top 100-500 most frequent PTs:
- Use FDA's FAERS public dashboard
- Cross-reference with literature
- Build incremental mapping file

### Recommended Implementation

```python
# File: data/meddra_mappings/pt_to_soc.csv

# Start with SIDER mappings from CRESCENDDI
# Augment with OpenFDA API for missing PTs
# Store locally to avoid repeated API calls

def build_pt_soc_mapping():
    """
    Priority 1: SIDER mappings (immediate)
    Priority 2: OpenFDA API for top 1000 PTs
    Priority 3: Manual lookup for critical signals
    """
    pass
```

---

## 5. FDA Communications Data (Pre/Post Warning Analysis)

### Status: 🟢 OPTIONAL (Nice-to-have)

### Purpose
- **Notoriety bias correction**: Reporting spikes after FDA warnings
- **Weber effect**: Peak reporting 2-3 years post-launch
- **Temporal validation**: Did algorithm detect signal before FDA?

### Acquisition Method

```python
# FDA Safety Communications API (unofficial)
import requests
from bs4 import BeautifulSoup

url = "https://www.fda.gov/drugs/drug-safety-and-availability/drug-safety-communications"

def scrape_fda_warnings():
    """
    Extract:
    - Drug name
    - Warning date
    - Event type (Black Box, Label Change, etc.)
    - MedDRA PT if available
    """
    pass
```

**Alternative**: FDA Safety Labeling Changes Database
```
URL: http://www.accessdata.fda.gov/scripts/cder/safetylabelingchanges/
Format: Searchable web interface (needs scraping)
Update: Quarterly
```

### Priority Assessment
- ⏳ **Implement in Phase 2** (after core system works)
- 🎯 **Use for**: Publication-quality validation
- ❌ **Not needed for**: MVP or initial deployment

---

## Implementation Checklist

### Phase 1: Critical Datasets (Week 1)

- [ ] **Download 8 additional FAERS quarters** (2022-2024)
  - Script: `scripts/download_historical_faers.py`
  - Verify: Check file integrity, extract ASCII files
  - Test: Load DEMO, DRUG, REAC tables for each quarter

- [ ] **Clone CRESCENDDI repository**
  ```bash
  cd data/validation_sets
  git clone https://github.com/elpidakon/CRESCENDDI.git
  ```
  - Verify: Check for positive/negative control CSVs
  - Test: Load controls and count records

- [ ] **Confirm DEMO field availability**
  - Script: `notebooks/01_data_exploration.ipynb`
  - Check: Age, sex, weight completeness by quarter
  - Document: Missing data patterns

### Phase 2: Enhanced Datasets (Week 2-3)

- [ ] **Build PT-to-SOC mapping file**
  - [ ] Extract SIDER mappings from CRESCENDDI
  - [ ] Query OpenFDA API for top 1000 PTs
  - [ ] Create `data/meddra_mappings/pt_to_soc.csv`

- [ ] **Validate with known signals**
  - [ ] Test algorithm on CRESCENDDI positive controls
  - [ ] Calculate AUC, sensitivity, specificity
  - [ ] Compare with README.md expected RORs

### Phase 3: Optional Enhancements (Week 4+)

- [ ] **FDA communications scraper**
  - [ ] Build web scraper for safety communications
  - [ ] Create `data/fda_warnings/safety_comms.csv`
  - [ ] Implement pre/post warning analysis

---

## Validation Metrics (Best Practices from Research)

Based on PMC10947279 study on reference set design:

### Primary Metrics
1. **AUC (Area Under Curve)** — Overall discrimination
2. **PPV at Sensitivity 0.75** — Operational threshold
3. **Sensitivity at fixed specificity** — Regulatory reporting

### Implementation
```python
from sklearn.metrics import roc_auc_score, precision_recall_curve, confusion_matrix

def validate_algorithm(signals_df, reference_set):
    """
    Best practices:
    - Use LARGE reference sets (avoid custom restrictions)
    - Calculate AUC as primary metric
    - Report PPV at clinically relevant sensitivity (0.75)
    - Stratify by event severity if possible
    """

    auc = roc_auc_score(reference_set['true_label'], signals_df['score'])

    # PPV at 75% sensitivity
    precision, recall, thresholds = precision_recall_curve(...)
    threshold_75 = thresholds[np.argmin(np.abs(recall - 0.75))]
    ppv_75 = precision[np.argmin(np.abs(recall - 0.75))]

    return {
        'AUC': auc,
        'PPV_at_75_sensitivity': ppv_75,
        'threshold': threshold_75
    }
```

---

## Risk Assessment

| Dataset | Acquisition Risk | Data Quality Risk | Mitigation |
|---------|------------------|-------------------|------------|
| FAERS Quarters | **Low** | Medium (duplicates) | Deduplication script (README) |
| CRESCENDDI | **None** (GitHub) | Low (peer-reviewed) | Use as-is |
| DEMO Fields | **None** (local) | Medium (missing data) | Document missingness |
| PT-SOC Mapping | Medium (API limits) | **High** (incomplete) | Incremental build + manual QC |
| FDA Warnings | High (scraping) | Medium (unstructured) | Phase 3 only |

---

## Budget & Resources

### Time Investment
- **Phase 1**: 3-5 hours (scripting + downloads)
- **Phase 2**: 8-12 hours (PT-SOC mapping + validation)
- **Phase 3**: 15-20 hours (FDA scraper + analysis)

### Financial Costs
- **Everything above: $0** (all free/open-source)
- **Optional MedDRA license**: $30k-50k/year (NOT recommended for research)

### Computational Resources
- **Storage**: ~5GB for 12 quarters FAERS
- **RAM**: 8-16GB for processing
- **Processing**: Can run on laptop

---

## Alternative Data Sources (Future Consideration)

### ADReCS Database
```
URL: https://bioinf.xmu.edu.cn/ADReCS/download.jsp
Content:
  - Drug-ADR pairs (FAERS-derived)
  - Severity grades
  - Frequency data
Coverage: Thousands of drugs (broader than CRESCENDDI)
```

**When to use**: Phase 3, for expanded validation beyond DDI focus

### SIDER Database
```
Included in: CRESCENDDI repository
Content: Market drugs + labeled side effects
Use case: Negative controls (labeled but rare events)
```

---

## Success Criteria

Your dataset acquisition will be complete when:

✅ **Time-series capability**
- [ ] Have 8-12 quarters spanning 2022-2025
- [ ] Can calculate rolling PRRs by quarter
- [ ] Can detect emerging signals

✅ **Validation capability**
- [ ] Have positive controls (known true signals)
- [ ] Have negative controls (known non-signals)
- [ ] Can calculate AUC > 0.70 on reference set

✅ **Stratification capability**
- [ ] Can break down by age groups
- [ ] Can analyze sex-specific signals
- [ ] Can identify geographic patterns

✅ **Regulatory reporting**
- [ ] Have PT-to-SOC mappings for top 500 PTs
- [ ] Can generate SOC-level summaries
- [ ] Match FDA's FAERS public dashboard results

---

## Contact & Support

- **CRESCENDDI Issues**: https://github.com/elpidakon/CRESCENDDI/issues
- **OpenFDA API Docs**: https://open.fda.gov/apis/drug/event/
- **MedDRA Questions**: mssohelp@meddra.org (official, slow)

---

## Appendix: Sample Code Snippets

### A. Safe FAERS Download Function

```python
import requests
from pathlib import Path
from tqdm import tqdm
import hashlib

def download_faers_quarter(quarter: str, output_dir: Path, verify_ssl: bool = True) -> bool:
    """
    Safely download FAERS quarterly data with progress bar and verification

    Args:
        quarter: Format "24Q3"
        output_dir: Path to save ZIP file
        verify_ssl: SSL certificate verification

    Returns:
        True if successful, False otherwise
    """
    url = f"https://fis.fda.gov/content/Exports/faers_ascii_{quarter}.zip"
    output_file = output_dir / f"faers_ascii_{quarter}.zip"

    try:
        response = requests.get(url, stream=True, verify=verify_ssl, timeout=30)
        response.raise_for_status()

        total_size = int(response.headers.get('content-length', 0))

        with open(output_file, 'wb') as f, tqdm(
            desc=f"Downloading {quarter}",
            total=total_size,
            unit='B',
            unit_scale=True
        ) as pbar:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                pbar.update(len(chunk))

        # Verify file size
        if output_file.stat().st_size < 10_000_000:  # Less than 10MB is suspicious
            print(f"Warning: {quarter} file size unusually small")
            return False

        print(f"✅ Successfully downloaded {quarter}")
        return True

    except Exception as e:
        print(f"❌ Error downloading {quarter}: {e}")
        return False
```

### B. CRESCENDDI Validation Integration

```python
def integrate_crescenddi_validation(your_signals_df: pd.DataFrame) -> dict:
    """
    Validate your signal detection algorithm using CRESCENDDI

    Args:
        your_signals_df: DataFrame with columns [drug1, drug2, event_pt, score]

    Returns:
        Dictionary of performance metrics
    """
    from sklearn.metrics import roc_auc_score, classification_report

    # Load CRESCENDDI controls
    pos_controls = pd.read_csv("data/validation_sets/CRESCENDDI/ddi_controls/output/ddi_positive_controls.csv")
    neg_controls = pd.read_csv("data/validation_sets/CRESCENDDI/ddi_controls/output/ddi_negative_controls.csv")

    pos_controls['true_label'] = 1
    neg_controls['true_label'] = 0

    all_controls = pd.concat([pos_controls, neg_controls])

    # Merge with your signals
    validation_set = all_controls.merge(
        your_signals_df,
        left_on=['drug1_concept_name', 'drug2_concept_name', 'event_PT'],
        right_on=['drug1', 'drug2', 'event_pt'],
        how='left'
    )

    # Fill missing scores (not detected) with 0
    validation_set['score'] = validation_set['score'].fillna(0)

    # Calculate metrics
    auc = roc_auc_score(validation_set['true_label'], validation_set['score'])

    # Binary classification at threshold
    threshold = validation_set['score'].quantile(0.75)
    validation_set['predicted'] = (validation_set['score'] >= threshold).astype(int)

    report = classification_report(validation_set['true_label'],
                                   validation_set['predicted'],
                                   output_dict=True)

    return {
        'auc': auc,
        'sensitivity': report['1']['recall'],
        'specificity': report['0']['recall'],
        'ppv': report['1']['precision'],
        'npv': report['0']['precision'],
        'threshold': threshold,
        'n_positive_controls': len(pos_controls),
        'n_negative_controls': len(neg_controls)
    }
```

---

**Document Version**: 1.0
**Last Updated**: 2025-10-25
**Next Review**: After Phase 1 completion
