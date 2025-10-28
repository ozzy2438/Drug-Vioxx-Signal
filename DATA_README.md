# Data Files Location

## 📁 Full Dataset Available on Google Drive

Due to GitHub's file size limitations, all large data files are hosted on Google Drive:

**🔗 Access Full Data:** [Google Drive Folder](https://drive.google.com/drive/folders/1eYXbIxuW1zqRvODwqTJONQ9osDjql1Am?usp=drive_link)

---

## What's Included on Google Drive

### 1. Raw FAERS Data (7.6 GB)
```
data/faers_raw/
├── 2023q1/ASCII/           # Q1 2023 FDA FAERS data
│   ├── DEMO23Q1.txt        # Demographics (1.47M reports)
│   ├── DRUG23Q1.txt        # Drug information
│   ├── REAC23Q1.txt        # Adverse reactions
│   ├── OUTC23Q1.txt        # Patient outcomes
│   ├── RPSR23Q1.txt        # Report sources
│   ├── THER23Q1.txt        # Therapy dates
│   └── INDI23Q1.txt        # Drug indications
└── [Additional quarters...]
```

### 2. Processed Data (1.2 GB)
```
data/faers_processed/
├── demo_clean.csv          # Cleaned demographics (226 MB)
├── drug_clean.csv          # Cleaned drug data (752 MB)
└── reac_clean.csv          # Cleaned reactions (199 MB)
```

### 3. Signal Detection Results (397 MB)
```
results/signals/
├── all_signals.csv         # 1,000,726 detected signals
├── high_priority_signals.csv  # 34,542 prioritized signals
└── full_analysis.csv       # Complete analysis with statistics
```

### 4. Validation Results
```
results/validation/
├── validation_results.csv      # CRESCENDDI comparison
└── validation_metrics.txt      # Performance metrics
```

---

## What's Included in This GitHub Repository

✅ **Scripts** - All Python code for data processing and analysis
✅ **Notebooks** - Jupyter notebooks with complete analysis
✅ **Visualizations** - Enhanced charts and LinkedIn carousel slides
✅ **Presentation** - Interactive HTML business presentation
✅ **Documentation** - README, methodology, and technical docs
✅ **Summary Files** - Small text files with key metrics

---

## How to Use the Data

### Option 1: Download from Google Drive
1. Visit the [Google Drive folder](https://drive.google.com/drive/folders/1eYXbIxuW1zqRvODwqTJONQ9osDjql1Am?usp=drive_link)
2. Download the `data/` and `results/` folders
3. Place them in the project root directory
4. Run the scripts or notebooks

### Option 2: Download Fresh FAERS Data
```bash
# Run the data download script
python scripts/01_download_faers.py

# Process the data
python scripts/02_preprocess_faers.py

# Run signal detection
python scripts/04_signal_detection.py
```

---

## Data Sources

**Primary Source:** FDA Adverse Event Reporting System (FAERS)
- URL: https://fis.fda.gov/extensions/FPD-QDE-FAERS/FPD-QDE-FAERS.html
- License: Public Domain
- Update Frequency: Quarterly

**Validation Source:** CRESCENDDI Dataset
- Publication: Scientific Data (2022)
- Type: Clinical reference standard for drug-drug interactions
- Size: 14,830 interaction pairs

---

## Important Notes

⚠️ **Data Privacy:** All FAERS data is de-identified and publicly available from the FDA
⚠️ **File Sizes:** Large CSV files require 8GB+ RAM to process
⚠️ **Processing Time:** Initial data processing takes ~2 hours on standard hardware

---

For questions about data access, please open an issue or contact the project maintainer.
