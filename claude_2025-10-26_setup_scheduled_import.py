#!/usr/bin/env python3
"""
Setup Scheduled Task for EDINET Import
Creates a Windows Task Scheduler task to run imports automatically
Created: 2025-10-26
"""

import os
import sys
import subprocess
from pathlib import Path

def setup_scheduled_task():
    """Create a Windows scheduled task for automatic imports"""

    print("=" * 80)
    print("EDINET Scheduled Import Setup")
    print("=" * 80)
    print()

    # Get paths
    base_dir = Path(__file__).parent
    batch_file = base_dir / "claude_2025-10-26_import_new_data.bat"

    if not batch_file.exists():
        print(f"[ERROR] Batch file not found: {batch_file}")
        return False

    # Task details
    task_name = "EDINET_Incremental_Import"

    print("[INFO] This will create a scheduled task with the following settings:")
    print(f"  Task Name: {task_name}")
    print(f"  Script: {batch_file}")
    print()
    print("You can choose the schedule:")
    print("  1. Every hour")
    print("  2. Every 2 hours")
    print("  3. Every 4 hours")
    print("  4. Daily at specific time")
    print("  5. Manual setup (create task but don't schedule)")
    print()

    choice = input("Enter your choice (1-5): ").strip()

    # Build schtasks command
    cmd_base = [
        "schtasks",
        "/Create",
        "/TN", task_name,
        "/TR", str(batch_file),
        "/F"  # Force overwrite if exists
    ]

    if choice == "1":
        # Every hour
        cmd = cmd_base + ["/SC", "HOURLY", "/MO", "1"]
        schedule_desc = "Every 1 hour"
    elif choice == "2":
        # Every 2 hours
        cmd = cmd_base + ["/SC", "HOURLY", "/MO", "2"]
        schedule_desc = "Every 2 hours"
    elif choice == "3":
        # Every 4 hours
        cmd = cmd_base + ["/SC", "HOURLY", "/MO", "4"]
        schedule_desc = "Every 4 hours"
    elif choice == "4":
        # Daily at specific time
        time_input = input("Enter time (HH:MM, 24-hour format, e.g., 14:30): ").strip()
        cmd = cmd_base + ["/SC", "DAILY", "/ST", time_input]
        schedule_desc = f"Daily at {time_input}"
    elif choice == "5":
        # Manual - create but don't schedule
        print("\n[INFO] Creating task without automatic schedule...")
        print("[INFO] You can configure the schedule manually in Task Scheduler")
        cmd = cmd_base + ["/SC", "ONCE", "/ST", "23:59", "/SD", "12/31/2099"]
        schedule_desc = "Manual trigger only"
    else:
        print("[ERROR] Invalid choice")
        return False

    print()
    print(f"[INFO] Creating scheduled task: {schedule_desc}")
    print()

    try:
        # Run schtasks command
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            print("[SUCCESS] Scheduled task created successfully!")
            print()
            print("Task Details:")
            print(f"  Name: {task_name}")
            print(f"  Schedule: {schedule_desc}")
            print(f"  Script: {batch_file}")
            print()
            print("To manage this task:")
            print("  - Open 'Task Scheduler' (taskschd.msc)")
            print(f"  - Find task: {task_name}")
            print("  - You can enable/disable, modify schedule, or delete it")
            print()
            print("To run manually:")
            print(f"  schtasks /Run /TN {task_name}")
            print()
            print("To delete:")
            print(f"  schtasks /Delete /TN {task_name} /F")
            return True
        else:
            print(f"[ERROR] Failed to create scheduled task")
            print(f"Error: {result.stderr}")
            return False

    except Exception as e:
        print(f"[ERROR] Exception: {e}")
        return False

def main():
    print()
    print("This script will create a Windows scheduled task to automatically")
    print("import new EDINET data files at regular intervals.")
    print()

    confirm = input("Do you want to continue? (y/n): ").strip().lower()

    if confirm != 'y':
        print("[INFO] Setup cancelled")
        return

    print()
    success = setup_scheduled_task()

    if not success:
        print()
        print("[INFO] Alternative: Run manually whenever needed")
        print("       Double-click: claude_2025-10-26_import_new_data.bat")
        print("       Or run: python claude_2025-10-26_incremental_import.py")

if __name__ == "__main__":
    main()
