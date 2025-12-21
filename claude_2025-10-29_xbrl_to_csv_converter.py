#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
XBRL to CSV Converter for EDINET Data
Converts raw XBRL files to CSV format for directories that only have XBRL folder
Created: 2025-10-29
"""

import os
import csv
import xml.etree.ElementTree as ET
from pathlib import Path
import logging
import sys
import io

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('xbrl_conversion_log.txt', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

# Base directory
BASE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
UNZIP_DIR = BASE_DIR / "edinet_downloads" / "unzip"

def parse_xbrl_to_csv(xbrl_file, csv_file):
    """Parse XBRL file and convert to CSV"""
    try:
        # Parse XBRL file
        tree = ET.parse(xbrl_file)
        root = tree.getroot()

        # Prepare CSV data
        csv_data = []

        # Define namespaces
        namespaces = {
            'xbrli': 'http://www.xbrl.org/2003/instance',
            'xbrldi': 'http://xbrl.org/2006/xbrldi',
            'xlink': 'http://www.w3.org/1999/xlink',
            'link': 'http://www.xbrl.org/2003/linkbase',
            'iso4217': 'http://www.xbrl.org/2003/iso4217'
        }

        # Extract all financial data elements
        for elem in root.iter():
            # Skip non-data elements
            if elem.tag.startswith('{'):
                namespace, tag = elem.tag[1:].split('}')
                if namespace in ['http://www.xbrl.org/2003/instance', 'http://xbrl.org/2006/xbrldi']:
                    continue
            else:
                tag = elem.tag

            # Get element attributes
            context_ref = elem.get('contextRef', '')
            unit_ref = elem.get('unitRef', '')
            decimals = elem.get('decimals', '')

            # Get element value
            value = elem.text if elem.text else ''

            # Skip empty values
            if not value.strip():
                continue

            # Create row for CSV
            row = {
                '要素ID': tag,
                '項目名': tag,  # Will be same as element ID for now
                'コンテキストID': context_ref,
                '相対年度': '',  # Will be extracted from context
                '連結・個別': '',
                '期間・時点': '',
                'ユニットID': unit_ref,
                '単位': unit_ref,
                '値': value
            }

            csv_data.append(row)

        # Write to CSV
        if csv_data:
            with open(csv_file, 'w', encoding='utf-16', newline='') as f:
                fieldnames = ['要素ID', '項目名', 'コンテキストID', '相対年度',
                             '連結・個別', '期間・時点', 'ユニットID', '単位', '値']
                writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter='\t')
                writer.writeheader()
                writer.writerows(csv_data)

            return len(csv_data)
        else:
            return 0

    except Exception as e:
        logging.error(f"Error parsing XBRL: {e}")
        return 0

def process_directory(directory_path):
    """Process a single directory to convert XBRL to CSV"""
    xbrl_dir = directory_path / "XBRL"

    # Check if XBRL directory exists but no XBRL_TO_CSV
    if xbrl_dir.exists() and not (directory_path / "XBRL_TO_CSV").exists():
        # Create XBRL_TO_CSV directory
        csv_dir = directory_path / "XBRL_TO_CSV"
        csv_dir.mkdir(exist_ok=True)

        # Find main XBRL file (usually the largest one)
        xbrl_files = list(xbrl_dir.glob("*.xbrl"))
        if not xbrl_files:
            return False

        # Use the largest XBRL file (usually contains the main data)
        main_xbrl = max(xbrl_files, key=lambda f: f.stat().st_size)

        # Create CSV filename
        csv_filename = f"jpcrp030000-asr-001_{directory_path.name}.csv"
        csv_path = csv_dir / csv_filename

        # Convert XBRL to CSV
        records = parse_xbrl_to_csv(main_xbrl, csv_path)

        if records > 0:
            logging.info(f"  ✅ Converted {records} records to CSV")
            return True
        else:
            logging.warning(f"  ⚠️ No data extracted from XBRL")
            return False

    return False

def main():
    """Main conversion process"""
    logging.info("="*80)
    logging.info("XBRL TO CSV CONVERTER")
    logging.info("="*80)

    # Get all directories
    all_dirs = [d for d in UNZIP_DIR.iterdir() if d.is_dir()]

    # Filter directories that need conversion (have XBRL but no XBRL_TO_CSV)
    need_conversion = []
    for d in all_dirs:
        if (d / "XBRL").exists() and not (d / "XBRL_TO_CSV").exists():
            need_conversion.append(d)

    logging.info(f"Total directories: {len(all_dirs)}")
    logging.info(f"Need conversion: {len(need_conversion)}")
    logging.info("")

    # Process each directory
    successful = 0
    failed = 0

    for i, directory in enumerate(need_conversion, 1):
        if i % 100 == 0:
            logging.info(f"\nProgress: {i}/{len(need_conversion)} ({i*100/len(need_conversion):.1f}%)")
            logging.info(f"Successful: {successful}, Failed: {failed}\n")

        logging.info(f"[{i}/{len(need_conversion)}] Processing: {directory.name}")

        if process_directory(directory):
            successful += 1
        else:
            failed += 1

    # Final summary
    logging.info("")
    logging.info("="*80)
    logging.info("CONVERSION COMPLETE")
    logging.info("="*80)
    logging.info(f"Total processed: {len(need_conversion)}")
    logging.info(f"✅ Successful: {successful}")
    logging.info(f"❌ Failed: {failed}")

    return successful

if __name__ == "__main__":
    converted = main()
    if converted > 0:
        logging.info(f"\n✅ Now ready to import {converted} new CSV files!")
        logging.info("Run the import script again to import these new files.")