"""
Environment and Dependencies Checker
Verifies that all required packages and resources are available
"""

import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Check Python version"""
    print("\n" + "=" * 60)
    print("PYTHON VERSION CHECK")
    print("=" * 60)

    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")

    if version.major == 3 and version.minor >= 8:
        print("✓ Python version is compatible (>= 3.8)")
        return True
    else:
        print("✗ Python version must be >= 3.8")
        return False


def check_packages():
    """Check required packages"""
    print("\n" + "=" * 60)
    print("PACKAGE DEPENDENCIES CHECK")
    print("=" * 60)

    required_packages = [
        'pandas', 'numpy', 'scipy', 'requests', 'plotly',
        'streamlit', 'statsmodels', 'scikit-learn'
    ]

    all_installed = True

    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package:15s} installed")
        except ImportError:
            print(f"✗ {package:15s} NOT installed")
            all_installed = False

    return all_installed


def check_data_directories():
    """Check if data directories exist"""
    print("\n" + "=" * 60)
    print("DATA DIRECTORIES CHECK")
    print("=" * 60)

    dirs = [
        "data/faers_raw",
        "data/faers_processed",
        "results",
        "logs"
    ]

    for directory in dirs:
        path = Path(directory)
        if path.exists():
            print(f"✓ {directory:25s} exists")
        else:
            print(f"⚠ {directory:25s} NOT found (will be created)")

    return True


def check_downloaded_data():
    """Check if FAERS data has been downloaded"""
    print("\n" + "=" * 60)
    print("DOWNLOADED DATA CHECK")
    print("=" * 60)

    raw_dir = Path("data/faers_raw")

    if not raw_dir.exists():
        print("✗ data/faers_raw directory not found")
        print("  Run: python scripts/01_download_faers_data.py")
        return False

    # Check for ZIP files
    zip_files = list(raw_dir.glob("*.zip"))
    print(f"\nZIP files found: {len(zip_files)}")
    for zf in zip_files:
        size_mb = zf.stat().st_size / (1024 * 1024)
        print(f"  {zf.name:30s} {size_mb:6.1f} MB")

    # Check for extracted directories
    quarter_dirs = [d for d in raw_dir.iterdir() if d.is_dir()]
    print(f"\nExtracted quarters: {len(quarter_dirs)}")
    for qd in quarter_dirs:
        txt_files = list(qd.glob("*.txt"))
        print(f"  {qd.name:10s} {len(txt_files)} files")

    if len(quarter_dirs) > 0:
        print("\n✓ FAERS data downloaded and extracted")
        return True
    else:
        print("\n⚠ FAERS data needs to be downloaded")
        print("  Run: python scripts/01_download_faers_data.py")
        return False


def main():
    """Run all checks"""
    print("\n" + "=" * 60)
    print("DRUG SAFETY SIGNAL DETECTION")
    print("Environment and Dependencies Checker")
    print("=" * 60)

    results = {
        'Python version': check_python_version(),
        'Required packages': check_packages(),
        'Data directories': check_data_directories(),
        'Downloaded data': check_downloaded_data()
    }

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    all_passed = all(results.values())

    for check, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {check:25s} {status}")

    if all_passed:
        print("\n✓ Environment is ready!")
        print("\nNext steps:")
        print("  1. python scripts/01_download_faers_data.py  (if not done)")
        print("  2. python scripts/00_inspect_faers_structure.py")
        print("  3. python scripts/02_clean_and_deduplicate.py")
    else:
        print("\n⚠ Some checks failed. Please review the output above.")
        print("\nTo install missing packages:")
        print("  pip install -r requirements.txt")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
