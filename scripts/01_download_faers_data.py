"""
FAERS Data Download Script
Downloads quarterly FAERS data from FDA website
"""

import os
import requests
from pathlib import Path
import zipfile
from tqdm import tqdm

# Define quarters to download with correct URL format
QUARTERS = [
    ("2024q3", "24Q3"),  # 2024 Q3 (July-Sept 2024)
    ("2024Q4", "24Q4"),  # 2024 Q4 (Oct-Dec 2024)
    ("2025q1", "25Q1"),  # 2025 Q1 (Jan-Mar 2025)
    ("2025q2", "25Q2"),  # 2025 Q2 (Apr-Jun 2025)
]

BASE_URL = "https://fis.fda.gov/content/Exports/faers_ascii_{}.zip"
DATA_DIR = Path("data/faers_raw")
DATA_DIR.mkdir(parents=True, exist_ok=True)


def download_file(url, destination):
    """
    Download a file with progress bar
    """
    response = requests.get(url, stream=True)
    response.raise_for_status()

    total_size = int(response.headers.get('content-length', 0))

    with open(destination, 'wb') as f, tqdm(
        desc=destination.name,
        total=total_size,
        unit='iB',
        unit_scale=True,
        unit_divisor=1024,
    ) as bar:
        for data in response.iter_content(chunk_size=1024):
            size = f.write(data)
            bar.update(size)

    return destination


def extract_zip(zip_path, extract_to):
    """
    Extract ZIP file to specified directory
    """
    print(f"Extracting {zip_path.name}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print(f"Extracted to {extract_to}")


def main():
    """
    Main function to download all FAERS quarters
    """
    print("=" * 60)
    print("FAERS DATA DOWNLOAD SCRIPT")
    print("=" * 60)
    print(f"\nDownloading {len(QUARTERS)} quarters of FAERS data...")
    print(f"Destination: {DATA_DIR.absolute()}\n")

    for url_quarter, folder_name in QUARTERS:
        print(f"\n{'=' * 60}")
        print(f"Processing Quarter: {folder_name}")
        print(f"{'=' * 60}")

        # Construct URL and file path
        url = BASE_URL.format(url_quarter)
        zip_filename = f"faers_ascii_{folder_name}.zip"
        zip_path = DATA_DIR / zip_filename
        extract_dir = DATA_DIR / folder_name

        # Download if not already exists
        if zip_path.exists():
            print(f"✓ ZIP file already exists: {zip_filename}")
        else:
            try:
                print(f"Downloading from: {url}")
                download_file(url, zip_path)
                print(f"✓ Downloaded: {zip_filename}")
            except requests.exceptions.RequestException as e:
                print(f"✗ Error downloading {folder_name}: {e}")
                continue

        # Extract if not already extracted
        if extract_dir.exists():
            print(f"✓ Already extracted to: {extract_dir.name}/")
        else:
            try:
                extract_dir.mkdir(parents=True, exist_ok=True)
                extract_zip(zip_path, extract_dir)
                print(f"✓ Extracted to: {extract_dir.name}/")
            except Exception as e:
                print(f"✗ Error extracting {folder_name}: {e}")
                continue

    print("\n" + "=" * 60)
    print("DOWNLOAD COMPLETE!")
    print("=" * 60)
    print(f"\nData location: {DATA_DIR.absolute()}")

    # List downloaded files
    print("\nDownloaded quarters:")
    for _, folder_name in QUARTERS:
        quarter_dir = DATA_DIR / folder_name
        if quarter_dir.exists():
            files = list(quarter_dir.glob("*.txt"))
            print(f"  ✓ {folder_name}: {len(files)} files")
        else:
            print(f"  ✗ {folder_name}: Not found")


if __name__ == "__main__":
    main()
