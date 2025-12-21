#!/usr/bin/env python3
"""
RPA script to automatically insert SVG files into PowerPoint
Opens PowerPoint and uses UI automation to insert SVGs
"""
import os
import sys
import time
import re
from pathlib import Path
import pyautogui
import subprocess

def natural_sort_key(filename):
    """Natural sorting for filenames"""
    parts = re.split(r'(\d+)', str(filename))
    return [int(part) if part.isdigit() else part for part in parts]

def wait_and_click(x, y, delay=0.5):
    """Move to position and click"""
    time.sleep(delay)
    pyautogui.click(x, y)

def main():
    # Configuration
    svg_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\1929_日特建設\0000_Project\integrated_report\pdf\追加修正依頼_2025-11-26")
    pptx_path = svg_dir / "1929_日特建設様_追加修正_JPR_2025-11-28.pptx"

    print("RPA: SVG to PowerPoint Automation")
    print("=" * 60)

    # Get all SVG files
    svg_files = sorted(list(svg_dir.glob("*.svg")), key=natural_sort_key)

    if not svg_files:
        print("[ERROR] No SVG files found")
        return 1

    print(f"Found {len(svg_files)} SVG files to insert")
    for svg in svg_files:
        print(f"  - {svg.name}")

    print("\n[INFO] Opening PowerPoint...")
    print("[INFO] IMPORTANT: Please do not move your mouse during automation!")
    print("[INFO] Starting in 5 seconds...")
    time.sleep(5)

    # Open PowerPoint file
    try:
        os.startfile(str(pptx_path))
        print("[OK] Opened PowerPoint")
    except Exception as e:
        print(f"[ERROR] Could not open PowerPoint: {e}")
        return 1

    # Wait for PowerPoint to fully load
    print("[INFO] Waiting for PowerPoint to load...")
    time.sleep(10)

    # Process each SVG file
    for idx, svg_file in enumerate(svg_files, 1):
        print(f"\n[{idx}/{len(svg_files)}] Processing: {svg_file.name}")

        # Add new slide (Ctrl+M)
        print("  Adding new slide...")
        pyautogui.hotkey('ctrl', 'm')
        time.sleep(1)

        # Insert > Pictures > This Device
        # Use Alt+N to open Insert tab
        print("  Opening Insert menu...")
        pyautogui.hotkey('alt', 'n')
        time.sleep(0.5)

        # Press P for Pictures
        pyautogui.press('p')
        time.sleep(0.5)

        # Press D for This Device
        pyautogui.press('d')
        time.sleep(2)

        # File dialog should now be open
        print("  File dialog opened, selecting SVG...")

        # Type the full path to the SVG file
        svg_path_str = str(svg_file.absolute())
        pyautogui.write(svg_path_str, interval=0.01)
        time.sleep(0.5)

        # Press Enter to insert
        pyautogui.press('enter')
        time.sleep(2)

        print(f"  [OK] Inserted {svg_file.name}")

    print("\n" + "=" * 60)
    print(f"[COMPLETE] Inserted {len(svg_files)} SVG files")
    print("[INFO] Please save the PowerPoint file manually (Ctrl+S)")
    print("\nPress Ctrl+S now to save, or save manually later.")

    return 0

if __name__ == "__main__":
    # Disable pyautogui fail-safe
    pyautogui.FAILSAFE = True  # Move mouse to corner to stop
    pyautogui.PAUSE = 0.5  # Small pause between commands

    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n[INFO] Automation stopped by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Automation failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
