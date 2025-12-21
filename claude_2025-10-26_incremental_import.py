#!/usr/bin/env python3
"""
EDINET Incremental Data Import
Imports only new ZIP files that haven't been processed yet
Created: 2025-10-26
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime

# Base directory
BASE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
PROCESSOR_SCRIPT = BASE_DIR / "EDINET" / "importers" / "claude_2025-10-26_securities_report_processor.py"

def run_incremental_import():
    """Run the securities processor to import new files only"""

    print("=" * 80)
    print("EDINET Incremental Import")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Check if processor exists
    if not PROCESSOR_SCRIPT.exists():
        print(f"[ERROR] Processor script not found: {PROCESSOR_SCRIPT}")
        return False

    print("[INFO] Running securities report processor...")
    print("[INFO] Only new/unprocessed files will be imported")
    print()

    # Run the processor
    result = subprocess.run(
        [sys.executable, str(PROCESSOR_SCRIPT)],
        cwd=str(BASE_DIR)
    )

    print()
    print("=" * 80)
    if result.returncode == 0:
        print("[SUCCESS] Incremental import completed")
    else:
        print(f"[ERROR] Import failed with return code: {result.returncode}")
    print(f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    return result.returncode == 0

if __name__ == "__main__":
    success = run_incremental_import()
    sys.exit(0 if success else 1)
