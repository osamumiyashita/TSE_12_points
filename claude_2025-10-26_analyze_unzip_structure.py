#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Analyze unzip directory structure to understand folder hierarchy and CSV files"""
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UNZIP_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\unzip")

print("=" * 80)
print("Analyzing Unzip Directory Structure")
print("=" * 80)
print()

# Get all folders
folders = [f for f in UNZIP_DIR.iterdir() if f.is_dir()]
print(f"Total folders: {len(folders)}")
print()

# Analyze first 5 folders
print("Analyzing first 5 folders:")
print()

for i, folder in enumerate(folders[:5], 1):
    print(f"[{i}] Folder: {folder.name}")

    # Check for subfolders
    subfolders = [s for s in folder.iterdir() if s.is_dir()]
    if subfolders:
        print(f"    Subfolders: {[s.name for s in subfolders]}")

        # Check CSV files in each subfolder
        for subfolder in subfolders:
            csv_files = list(subfolder.glob("*.csv"))
            if csv_files:
                print(f"      In {subfolder.name}/:")
                for csv in csv_files:
                    size_mb = csv.stat().st_size / (1024 * 1024)
                    print(f"        - {csv.name} ({size_mb:.2f} MB)")

    # Check CSV files in root of company folder
    csv_files_root = list(folder.glob("*.csv"))
    if csv_files_root:
        print(f"    CSV files in root:")
        for csv in csv_files_root:
            size_mb = csv.stat().st_size / (1024 * 1024)
            print(f"      - {csv.name} ({size_mb:.2f} MB)")

    print()

# Extract EDINET codes from folder names
print("=" * 80)
print("Extracting EDINET codes from folder names:")
print()

edinet_codes = set()
for folder in folders:
    # Folder format: 1301_E00012_yuho_2025-06
    parts = folder.name.split('_')
    if len(parts) >= 2 and parts[1].startswith('E'):
        edinet_codes.add(parts[1])

print(f"Total unique EDINET codes: {len(edinet_codes)}")
print(f"First 20 EDINET codes: {sorted(list(edinet_codes))[:20]}")
print()

# Summary
print("=" * 80)
print("Summary:")
print("=" * 80)
print(f"Total folders with unzipped data: {len(folders)}")
print(f"Total unique companies (EDINET codes): {len(edinet_codes)}")
print()
