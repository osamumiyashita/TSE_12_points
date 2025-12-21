#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unzip ALL files from zip directory to unzip directory
CRITICAL: Must ALWAYS unzip files permanently before importing!

Source: edinet_downloads/zip/*.zip
Destination: edinet_downloads/unzip/

Created: 2025-10-26
"""

import os
import sys
import io
import zipfile
from pathlib import Path

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Directories
BASE_DIR = Path(__file__).parent
ZIP_DIR = BASE_DIR / "edinet_downloads" / "zip"
UNZIP_DIR = BASE_DIR / "edinet_downloads" / "unzip"

# Create unzip directory
UNZIP_DIR.mkdir(parents=True, exist_ok=True)


def unzip_file(zip_path: Path, extract_to: Path) -> tuple:
    """Unzip a single file
    Returns: (success: bool, skipped: bool)
    """
    try:
        # Create company folder based on ZIP filename
        # Example: 1301_E00012_yuho_2025-06.zip -> E00012
        parts = zip_path.stem.split('_')
        if len(parts) >= 2:
            company_code = parts[1]  # E00012
        else:
            company_code = zip_path.stem

        # Create company-specific folder
        company_folder = extract_to / company_code

        # SKIP if folder already exists and contains files
        if company_folder.exists() and any(company_folder.iterdir()):
            return (True, True)  # Success but skipped

        company_folder.mkdir(parents=True, exist_ok=True)

        # Extract
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(company_folder)

        return (True, False)  # Success, not skipped
    except Exception as e:
        print(f"  ✗ Failed to unzip {zip_path.name}: {e}")
        return (False, False)  # Failed


def main():
    """Main execution"""
    print("=" * 80)
    print("EDINET ZIP File Extractor")
    print("=" * 80)
    print()
    print(f"Source: {ZIP_DIR}")
    print(f"Destination: {UNZIP_DIR}")
    print()

    # Check source directory
    if not ZIP_DIR.exists():
        print(f"[ERROR] ZIP directory not found: {ZIP_DIR}")
        return

    # Get all ZIP files
    zip_files = sorted(ZIP_DIR.glob("*.zip"))
    total_files = len(zip_files)

    if total_files == 0:
        print("[INFO] No ZIP files found")
        return

    print(f"Found {total_files} ZIP files")
    print()
    print("=" * 80)
    print()

    # Unzip all files
    success_count = 0
    skipped_count = 0
    failed_count = 0

    for i, zip_file in enumerate(zip_files, 1):
        print(f"[{i}/{total_files}] {zip_file.name}...", end=" ")

        success, skipped = unzip_file(zip_file, UNZIP_DIR)

        if success:
            if skipped:
                print("⊙ (already exists)")
                skipped_count += 1
            else:
                print("✓")
                success_count += 1
        else:
            print("✗")
            failed_count += 1

    # Summary
    print()
    print("=" * 80)
    print("Extraction Summary")
    print("=" * 80)
    print(f"Total files: {total_files}")
    print(f"Newly extracted: {success_count}")
    print(f"Skipped (already exists): {skipped_count}")
    print(f"Failed: {failed_count}")
    print()
    print(f"Unzipped files saved to: {UNZIP_DIR}")
    print("=" * 80)


if __name__ == "__main__":
    main()
