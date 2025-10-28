# Data Collection Step - Summary

## Objectives
Download and organize FDA FAERS (FDA Adverse Event Reporting System) quarterly data files for pharmacovigilance signal detection analysis.

## Data Source
- **Database**: FDA FAERS (FDA Adverse Event Reporting System)
- **URL**: https://fis.fda.gov/extensions/FPD-QDE-FAERS/FPD-QDE-FAERS.html
- **Format**: ASCII (pipe-delimited text files)
- **Quarters Downloaded**: 2024 Q3, Q4 and 2025 Q1, Q2

## FAERS Data Structure

### 7 Core Tables

| Table | Description | Key Fields | Purpose |
|-------|-------------|------------|---------|
| **DEMO** | Demographics & Administrative | `primaryid`, `caseid`, `caseversion`, `age`, `sex`, `weight`, `reporter_country` | Patient demographics, report metadata |
| **DRUG** | Drug Information | `primaryid`, `drug_seq`, `drugname`, `prod_ai`, `route`, `dose_amt` | Medications involved in the report |
| **REAC** | Adverse Reactions | `primaryid`, `pt` (Preferred Term) | Adverse events experienced |
| **OUTC** | Patient Outcomes | `primaryid`, `outc_cod` | Outcomes (death, hospitalization, etc.) |
| **RPSR** | Report Sources | `primaryid`, `rpsr_cod` | Reporter type (physician, consumer, etc.) |
| **THER** | Therapy Dates | `primaryid`, `drug_seq`, `start_dt`, `end_dt` | Drug therapy start/end dates |
| **INDI** | Indications | `primaryid`, `drug_seq`, `indi_pt` | Indication for drug use |

### Key Relationships

```
DEMO (primaryid) ─┬─ DRUG (primaryid + drug_seq)
                  │   ├─ THER (primaryid + drug_seq)
                  │   └─ INDI (primaryid + drug_seq)
                  ├─ REAC (primaryid)
                  ├─ OUTC (primaryid)
                  └─ RPSR (primaryid)
```

## File Naming Convention

**ZIP files**: `faers_ascii_YYQq.zip`
- Example: `faers_ascii_24Q3.zip` (2024 Quarter 3)

**Extracted files**: `TABLENAME##Qq.txt`
- Example: `DEMO24Q3.txt`, `DRUG24Q3.txt`, etc.
- Delimiter: `$` (dollar sign)
- Encoding: UTF-8

## Data Collection Process

### Step 1: Download Script (`01_download_faers_data.py`)

**Features:**
- Automatically downloads specified quarters from FDA
- Shows progress bars for each file
- Auto-extracts ZIP files
- Handles errors gracefully
- Resumes if interrupted (skips already downloaded files)

**Usage:**
```bash
python scripts/01_download_faers_data.py
```

### Step 2: File Organization

```
data/faers_raw/
├── 24Q3/
│   ├── DEMO24Q3.txt
│   ├── DRUG24Q3.txt
│   ├── REAC24Q3.txt
│   ├── OUTC24Q3.txt
│   ├── RPSR24Q3.txt
│   ├── THER24Q3.txt
│   ├── INDI24Q3.txt
│   └── README.txt
├── 24Q4/  (similar structure)
├── 25Q1/  (similar structure)
└── 25Q2/  (similar structure)
```

## Data Quality Considerations

### Known Issues
1. **Drug Name Variability**: Same drug reported with multiple spellings
   - Example: "Aspirin", "ASA", "Acetylsalicylic Acid"
   - Solution: RxNorm standardization (Step 3)

2. **Duplicate Reports**: Same case reported multiple times
   - Deduplicate using: `caseid` + `caseversion` (keep most recent)
   - Solution: Deduplication script (Step 2)

3. **Missing Data**: 20-30% of fields may be incomplete
   - Handle appropriately in analysis
   - Document missingness patterns

4. **Reporting Bias**:
   - Serious events over-reported
   - New drugs receive more attention
   - Media influence on reporting

## Expected Data Volume

### Per Quarter (Approximate)

| Quarter | ZIP Size | Extracted | Reports | Total Records |
|---------|----------|-----------|---------|---------------|
| 24Q3 | 60-65 MB | ~400 MB | ~150K | ~1-2M rows across tables |
| 24Q4 | 60-65 MB | ~400 MB | ~150K | ~1-2M rows |
| 25Q1 | 60-65 MB | ~400 MB | ~150K | ~1-2M rows |
| 25Q2 | 60-65 MB | ~400 MB | ~150K | ~1-2M rows |

**Total**: ~600K adverse event reports, ~6-8M total table rows

## Data Dictionary Highlights

### DEMO Table
- `primaryid`: Unique identifier for each report version
- `caseid`: Case number
- `caseversion`: Version number (multiple versions per case)
- `age`: Age in years
- `age_cod`: Age code (YR, DEC, WK, MON, DY, HR)
- `event_dt`: Date of adverse event (YYYYMMDD)
- `sex`: M/F/UNK
- `reporter_country`: ISO country code

### DRUG Table
- `drugname`: Drug name (as reported - needs normalization!)
- `prod_ai`: Product active ingredient
- `val_vbm`: Verbatim product name
- `role_cod`: Primary suspect (PS), Secondary suspect (SS), Concomitant (C), Interacting (I)
- `dechal`: De-challenge result
- `rechal`: Re-challenge result

### REAC Table
- `pt`: Preferred Term (MedDRA coded)
- Each reaction is a separate row

### OUTC Table
- `outc_cod`: DE (Death), LT (Life-Threatening), HO (Hospitalization), DS (Disability), CA (Congenital Anomaly), RI (Required Intervention), OT (Other)

## Verification Steps

### After Download Completion

1. **Check file count**:
   ```bash
   python scripts/00_inspect_faers_structure.py
   ```

2. **Verify data integrity**:
   - Each quarter should have 7 main .txt files
   - Files should be non-empty
   - Check for README files

3. **Quick statistics**:
   ```bash
   python scripts/check_environment.py
   ```

## Next Steps

Once downloads complete:

1. **Step 2**: Data Cleaning & Deduplication
   - Remove duplicate cases
   - Handle missing values
   - Standardize date formats
   - Script: `02_clean_and_deduplicate.py`

2. **Step 3**: Drug Name Normalization
   - Map drug names to RxNorm codes
   - Create drug dictionary
   - Script: `03_drug_normalization.py`

3. **Step 4**: Signal Detection
   - Calculate PRR/ROR metrics
   - Generate 2x2 contingency tables
   - Apply signal criteria
   - Script: `04_signal_detection.py`

## References

1. **FDA FAERS**: https://fis.fda.gov/extensions/FPD-QDE-FAERS/FPD-QDE-FAERS.html
2. **ICH E2B**: International safety reporting standard
3. **MedDRA**: Medical Dictionary for Regulatory Activities
4. **RxNorm**: https://www.nlm.nih.gov/research/umls/rxnorm/

## Timeline

- **Download**: 30-60 minutes (depending on network speed)
- **Extraction**: 5-10 minutes
- **Verification**: 2-3 minutes
- **Total**: ~1-2 hours

---

**Status**: Data collection in progress...
**Date**: 2025-10-22
**Next**: Await download completion, then proceed to cleaning phase
