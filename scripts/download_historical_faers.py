#!/usr/bin/env python3
"""
FAERS Historical Quarterly Data Downloader
==========================================

Safely downloads FAERS quarterly data files from FDA with:
- Progress bars
- Retry logic
- File integrity verification
- Automatic extraction

Usage:
    python scripts/download_historical_faers.py

Author: Drug Safety Signal Detection System
Date: 2025-10-25
"""

import requests
from pathlib import Path
from tqdm import tqdm
import time
import zipfile
import hashlib
from typing import List, Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FAERSDownloader:
    """Download and verify FAERS quarterly data files"""

    BASE_URL = "https://fis.fda.gov/content/Exports/faers_ascii_{quarter}.zip"

    # Quarters to download (excluding already downloaded: 2024q3, 2024q4, 2025q1, 2025q2)
    # Format: YYYYqN (e.g., 2022q1)
    QUARTERS_TO_DOWNLOAD = [
        "2022q1", "2022q2", "2022q3", "2022q4",
        "2023q1", "2023q2", "2023q3", "2023q4",
        "2024q1", "2024q2"
    ]

    def __init__(self, output_dir: Path):
        """
        Initialize downloader

        Args:
            output_dir: Directory to save downloaded files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Output directory: {self.output_dir}")
        logger.info(f"Quarters to download: {len(self.QUARTERS_TO_DOWNLOAD)}")

    def download_quarter(self, quarter: str, max_retries: int = 3) -> Optional[Path]:
        """
        Download a single FAERS quarter with retry logic

        Args:
            quarter: Quarter code (e.g., "22Q1")
            max_retries: Maximum number of retry attempts

        Returns:
            Path to downloaded ZIP file, or None if failed
        """
        url = self.BASE_URL.format(quarter=quarter)
        output_file = self.output_dir / f"faers_ascii_{quarter}.zip"

        # Skip if already downloaded
        if output_file.exists():
            file_size = output_file.stat().st_size
            if file_size > 10_000_000:  # At least 10MB
                logger.info(f"✓ {quarter} already downloaded ({file_size / 1_000_000:.1f} MB)")
                return output_file
            else:
                logger.warning(f"⚠ {quarter} exists but suspiciously small, re-downloading...")
                output_file.unlink()

        # Download with retries
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"📥 Downloading {quarter} (attempt {attempt}/{max_retries})...")

                response = requests.get(url, stream=True, timeout=60)
                response.raise_for_status()

                total_size = int(response.headers.get('content-length', 0))

                with open(output_file, 'wb') as f, tqdm(
                    desc=f"  {quarter}",
                    total=total_size,
                    unit='B',
                    unit_scale=True,
                    unit_divisor=1024,
                    ncols=80
                ) as pbar:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))

                # Verify file size
                actual_size = output_file.stat().st_size
                if actual_size < 10_000_000:
                    raise ValueError(f"File too small: {actual_size / 1_000_000:.1f} MB")

                logger.info(f"✅ {quarter} downloaded successfully ({actual_size / 1_000_000:.1f} MB)")
                return output_file

            except Exception as e:
                logger.error(f"❌ Attempt {attempt} failed for {quarter}: {e}")

                if output_file.exists():
                    output_file.unlink()

                if attempt < max_retries:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.info(f"⏳ Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"❌ Failed to download {quarter} after {max_retries} attempts")
                    return None

        return None

    def extract_quarter(self, zip_file: Path, extract_to: Optional[Path] = None) -> bool:
        """
        Extract FAERS ZIP file

        Args:
            zip_file: Path to ZIP file
            extract_to: Directory to extract to (default: same name as ZIP without extension)

        Returns:
            True if successful, False otherwise
        """
        if extract_to is None:
            extract_to = zip_file.parent / zip_file.stem

        try:
            logger.info(f"📦 Extracting {zip_file.name}...")

            with zipfile.ZipFile(zip_file, 'r') as zip_ref:
                zip_ref.extractall(extract_to)

            # Count extracted files
            extracted_files = list(extract_to.rglob('*'))
            logger.info(f"✅ Extracted {len(extracted_files)} files to {extract_to.name}/")

            return True

        except Exception as e:
            logger.error(f"❌ Extraction failed for {zip_file.name}: {e}")
            return False

    def verify_extraction(self, extract_dir: Path) -> bool:
        """
        Verify that FAERS tables were extracted correctly

        Expected tables: DEMO, DRUG, REAC, OUTC, RPSR, THER, INDI

        Args:
            extract_dir: Directory containing extracted files

        Returns:
            True if all expected tables found, False otherwise
        """
        expected_tables = ['DEMO', 'DRUG', 'REAC', 'OUTC', 'RPSR', 'THER', 'INDI']
        ascii_dir = extract_dir / 'ASCII'

        if not ascii_dir.exists():
            logger.warning(f"⚠ ASCII directory not found in {extract_dir.name}")
            return False

        found_tables = []
        for table in expected_tables:
            table_files = list(ascii_dir.glob(f"{table}*.txt"))
            if table_files:
                found_tables.append(table)

        logger.info(f"📊 Found {len(found_tables)}/{len(expected_tables)} expected tables")

        if len(found_tables) == len(expected_tables):
            logger.info(f"✅ All tables verified for {extract_dir.name}")
            return True
        else:
            missing = set(expected_tables) - set(found_tables)
            logger.warning(f"⚠ Missing tables: {missing}")
            return False

    def download_all(self, extract: bool = True) -> dict:
        """
        Download all quarters

        Args:
            extract: Whether to extract ZIP files after download

        Returns:
            Dictionary with download results
        """
        results = {
            'downloaded': [],
            'extracted': [],
            'failed': [],
            'skipped': []
        }

        logger.info(f"\n{'='*60}")
        logger.info(f"FAERS Historical Data Download")
        logger.info(f"{'='*60}\n")

        for i, quarter in enumerate(self.QUARTERS_TO_DOWNLOAD, 1):
            logger.info(f"\n[{i}/{len(self.QUARTERS_TO_DOWNLOAD)}] Processing {quarter}...")

            zip_file = self.download_quarter(quarter)

            if zip_file:
                results['downloaded'].append(quarter)

                if extract:
                    extract_dir = self.output_dir / quarter
                    if self.extract_quarter(zip_file, extract_dir):
                        results['extracted'].append(quarter)

                        # Verify extraction
                        self.verify_extraction(extract_dir)
                    else:
                        results['failed'].append(quarter)
            else:
                results['failed'].append(quarter)

            # Small delay to be nice to FDA servers
            if i < len(self.QUARTERS_TO_DOWNLOAD):
                time.sleep(2)

        # Summary
        logger.info(f"\n{'='*60}")
        logger.info(f"DOWNLOAD SUMMARY")
        logger.info(f"{'='*60}")
        logger.info(f"✅ Downloaded: {len(results['downloaded'])}")
        logger.info(f"📦 Extracted: {len(results['extracted'])}")
        logger.info(f"❌ Failed: {len(results['failed'])}")

        if results['failed']:
            logger.warning(f"\nFailed quarters: {', '.join(results['failed'])}")
            logger.info(f"You can re-run this script to retry failed downloads.")

        logger.info(f"\nAll files saved to: {self.output_dir}")

        return results

    def get_local_quarters(self) -> List[str]:
        """Get list of already downloaded quarters"""
        zip_files = list(self.output_dir.glob("faers_ascii_*.zip"))
        quarters = [f.stem.replace("faers_ascii_", "") for f in zip_files]
        return sorted(quarters)

    def status_report(self) -> None:
        """Print status report of available quarters"""
        local_quarters = self.get_local_quarters()
        all_quarters = [
            "2022q1", "2022q2", "2022q3", "2022q4",
            "2023q1", "2023q2", "2023q3", "2023q4",
            "2024q1", "2024q2", "2024q3", "2024q4",
            "2025q1", "2025q2"
        ]

        logger.info(f"\n{'='*60}")
        logger.info(f"FAERS DATA STATUS")
        logger.info(f"{'='*60}\n")
        logger.info(f"Available quarters: {len(local_quarters)}/{len(all_quarters)}")

        for year in ["2022", "2023", "2024", "2025"]:
            year_quarters = [q for q in all_quarters if q.startswith(year)]
            available = [q for q in year_quarters if q in local_quarters]
            logger.info(f"  {year}: {len(available)}/4 quarters")

        missing = set(all_quarters) - set(local_quarters)
        if missing:
            logger.info(f"\nMissing quarters: {', '.join(sorted(missing))}")
        else:
            logger.info(f"\n✅ All quarters available!")


def main():
    """Main entry point"""
    import sys

    # Get project root
    project_root = Path(__file__).parent.parent
    output_dir = project_root / "data" / "faers_raw"

    downloader = FAERSDownloader(output_dir)

    # Show current status
    downloader.status_report()

    # Ask user confirmation
    print(f"\n{'='*60}")
    print(f"This will download {len(downloader.QUARTERS_TO_DOWNLOAD)} FAERS quarters")
    print(f"Estimated size: ~600-700 MB")
    print(f"Estimated time: 10-20 minutes")
    print(f"{'='*60}\n")

    if len(sys.argv) > 1 and sys.argv[1] == "--yes":
        proceed = True
    else:
        response = input("Proceed with download? [y/N]: ").strip().lower()
        proceed = response in ['y', 'yes']

    if not proceed:
        logger.info("Download cancelled by user.")
        return

    # Download all quarters
    results = downloader.download_all(extract=True)

    # Final status
    logger.info("\n")
    downloader.status_report()

    # Exit code
    if results['failed']:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
