"""
Quick EDA Runner - Test if libraries work without Jupyter
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

print("=" * 60)
print("TESTING ENVIRONMENT")
print("=" * 60)

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)

print("✅ Libraries imported successfully")
print(f"   - pandas: {pd.__version__}")
print(f"   - numpy: {np.__version__}")
print(f"   - matplotlib: {matplotlib.__version__}")
print(f"   - seaborn: {sns.__version__}")

# Test data loading
# Get script directory and construct absolute path
script_dir = Path(__file__).parent
data_dir = script_dir.parent / 'data' / 'faers_raw' / '24Q3' / 'ASCII'

if not data_dir.exists():
    print(f"\n❌ Data directory not found: {data_dir}")
else:
    print(f"\n✅ Data directory found: {data_dir}")
    
    # Quick file check
    demo_file = data_dir / 'DEMO24Q3.txt'
    if demo_file.exists():
        print(f"✅ DEMO file exists: {demo_file.stat().st_size / 1_000_000:.1f} MB")
        
        # Try loading first 1000 rows
        print("\n🔄 Testing data load (first 1000 rows)...")
        demo_test = pd.read_csv(
            demo_file,
            delimiter='$',
            encoding='latin-1',
            low_memory=False,
            nrows=1000
        )
        print(f"✅ Successfully loaded {len(demo_test):,} rows, {len(demo_test.columns)} columns")
        print(f"   Columns: {', '.join(demo_test.columns[:5])}...")
    else:
        print(f"❌ DEMO file not found: {demo_file}")

print("\n" + "=" * 60)
print("ENVIRONMENT TEST COMPLETE")
print("=" * 60)


