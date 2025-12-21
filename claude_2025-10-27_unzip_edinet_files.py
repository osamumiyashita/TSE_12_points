#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET ZIP File Extractor
Unzips files from edinet_downloads/zip to edinet_downloads/unzip
Only extracts files that haven't been extracted yet.

Purpose:
- Check which ZIP files haven't been extracted
- Extract them to unzip directory
- Track progress and errors

Usage:
python claude_2025-10-27_unzip_edinet_files.py

Created: 2025-10-27
"""

import os
import sys
import io
from pathlib import Path
import zipfile
from datetime import datetime

# Setup UTF-8 output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Directories
ZIP_DIR = Path("edinet_downloads/zip")
UNZIP_DIR = Path("edinet_downloads/unzip")

# Create unzip directory if it doesn't exist
UNZIP_DIR.mkdir(parents=True, exist_ok=True)

def get_extracted_base_names():
    """Get set of already extracted file base names (without extension)"""
    if not UNZIP_DIR.exists():
        return set()

    extracted = set()
    for item in UNZIP_DIR.iterdir():
        if item.is_dir():
            extracted.add(item.name)

    return extracted

def get_zip_base_name(zip_path):
    """Get base name from ZIP file path (without .zip extension)"""
    return zip_path.stem

def unzip_file(zip_path, target_dir):
    """Extract a single ZIP file"""
    try:
        # Create directory for this ZIP file
        base_name = get_zip_base_name(zip_path)
        extract_path = target_dir / base_name
        extract_path.mkdir(exist_ok=True)

        # Extract
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(extract_path)

        return True, len(list(extract_path.iterdir()))

    except Exception as e:
        return False, str(e)

def main():
    """Main execution"""
    print("=" * 80)
    print("EDINET ZIP File Extractor")
    print("=" * 80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Check directories
    if not ZIP_DIR.exists():
        print(f"Error: ZIP directory not found: {ZIP_DIR}")
        return

    print(f"ZIP directory: {ZIP_DIR.absolute()}")
    print(f"UNZIP directory: {UNZIP_DIR.absolute()}")
    print()

    # Get all ZIP files
    zip_files = list(ZIP_DIR.glob("*.zip"))
    print(f"Total ZIP files: {len(zip_files)}")

    # Get already extracted files
    extracted_names = get_extracted_base_names()
    print(f"Already extracted: {len(extracted_names)}")

    # Find files that need extraction
    to_extract = [zf for zf in zip_files if get_zip_base_name(zf) not in extracted_names]
    print(f"Need to extract: {len(to_extract)}")
    print()

    if not to_extract:
        print("✓ All files already extracted!")
        return

    # Extract files
    print("Starting extraction...")
    print("-" * 80)

    stats = {
        'success': 0,
        'failed': 0,
        'total_files': 0
    }

    for i, zip_file in enumerate(to_extract, 1):
        base_name = get_zip_base_name(zip_file)
        file_size = zip_file.stat().st_size / 1024  # KB

        print(f"[{i}/{len(to_extract)}] {base_name} ({file_size:.1f} KB)...", end=" ")

        success, result = unzip_file(zip_file, UNZIP_DIR)

        if success:
            print(f"✓ ({result} files)")
            stats['success'] += 1
            stats['total_files'] += result
        else:
            print(f"✗ Error: {result}")
            stats['failed'] += 1

        # Progress update every 50 files
        if i % 50 == 0:
            print(f"\n--- Progress: {i}/{len(to_extract)} ({i/len(to_extract)*100:.1f}%) ---\n")

    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Successfully extracted: {stats['success']}")
    print(f"Failed: {stats['failed']}")
    print(f"Total files extracted: {stats['total_files']}")
    print(f"\n✓ Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
