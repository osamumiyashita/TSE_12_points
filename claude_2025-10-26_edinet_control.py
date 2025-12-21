#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EDINET Sync Control CLI
Control the EDINET daily sync scheduled task

Commands:
  python claude_2025-10-26_edinet_control.py setup    - Create scheduled task (midnight JST)
  python claude_2025-10-26_edinet_control.py start    - Enable scheduled task
  python claude_2025-10-26_edinet_control.py stop     - Disable scheduled task
  python claude_2025-10-26_edinet_control.py status   - Check task status
  python claude_2025-10-26_edinet_control.py run      - Run sync manually now
  python claude_2025-10-26_edinet_control.py logs     - Show recent log files
  python claude_2025-10-26_edinet_control.py remove   - Delete scheduled task

Created: 2025-10-26
"""

import sys
import io
import subprocess
import os
from pathlib import Path
from datetime import datetime
import json

# Set encoding for Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

TASK_NAME = "EDINET_Daily_Sync"
BASE_DIR = Path(__file__).parent
SCRIPT_PATH = BASE_DIR / "claude_2025-10-26_daily_edinet_sync.py"
LOG_DIR = BASE_DIR / "logs"


def run_command(cmd: list, capture=True) -> tuple:
    """Run a command and return (success, output)"""
    try:
        if capture:
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
            return result.returncode == 0, result.stdout + result.stderr
        else:
            result = subprocess.run(cmd)
            return result.returncode == 0, ""
    except Exception as e:
        return False, str(e)


def setup_task():
    """Create the scheduled task for midnight JST (00:00)"""
    print("=" * 80)
    print("EDINET Daily Sync - Setup Scheduled Task")
    print("=" * 80)
    print()

    # Check if script exists
    if not SCRIPT_PATH.exists():
        print(f"[ERROR] Script not found: {SCRIPT_PATH}")
        return False

    print("[INFO] Creating scheduled task with following settings:")
    print(f"  Task Name: {TASK_NAME}")
    print(f"  Script: {SCRIPT_PATH}")
    print(f"  Schedule: Daily at 00:00 (midnight JST)")
    print(f"  Python: {sys.executable}")
    print()

    # Create batch wrapper for better execution
    batch_file = BASE_DIR / "claude_2025-10-26_run_daily_sync.bat"
    batch_content = f'''@echo off
REM EDINET Daily Sync - Auto-generated wrapper
cd /d "{BASE_DIR}"
"{sys.executable}" "{SCRIPT_PATH}"
'''
    batch_file.write_text(batch_content, encoding='utf-8')
    print(f"[INFO] Created wrapper: {batch_file}")
    print()

    # Build schtasks command
    cmd = [
        "schtasks",
        "/Create",
        "/TN", TASK_NAME,
        "/TR", f'"{batch_file}"',
        "/SC", "DAILY",
        "/ST", "00:00",  # Midnight
        "/F",  # Force create (overwrite if exists)
        "/RL", "HIGHEST",  # Run with highest privileges
        "/RU", os.environ.get('USERNAME', 'SYSTEM')  # Run as current user
    ]

    print("[INFO] Creating scheduled task...")
    success, output = run_command(cmd)

    if success:
        print("[SUCCESS] Scheduled task created!")
        print()
        print("[OK] Task will run daily at midnight (00:00 JST)")
        print("[OK] Task is ENABLED by default")
        print()
        print("Control commands:")
        print(f"  python {Path(__file__).name} status  - Check status")
        print(f"  python {Path(__file__).name} stop    - Disable task")
        print(f"  python {Path(__file__).name} start   - Enable task")
        print(f"  python {Path(__file__).name} run     - Run now manually")
        print()
        return True
    else:
        print("[ERROR] Failed to create scheduled task")
        print(output)
        return False


def start_task():
    """Enable the scheduled task"""
    print(f"Enabling scheduled task: {TASK_NAME}...")

    cmd = ["schtasks", "/Change", "/TN", TASK_NAME, "/ENABLE"]
    success, output = run_command(cmd)

    if success:
        print("[SUCCESS] Task enabled - will run daily at midnight")
    else:
        print("[ERROR] Failed to enable task")
        print(output)

    return success


def stop_task():
    """Disable the scheduled task"""
    print(f"Disabling scheduled task: {TASK_NAME}...")

    cmd = ["schtasks", "/Change", "/TN", TASK_NAME, "/DISABLE"]
    success, output = run_command(cmd)

    if success:
        print("[SUCCESS] Task disabled - will NOT run automatically")
        print("[INFO] Re-enable with: python {} start".format(Path(__file__).name))
    else:
        print("[ERROR] Failed to disable task")
        print(output)

    return success


def check_status():
    """Check the status of the scheduled task"""
    print("=" * 80)
    print(f"EDINET Daily Sync - Task Status")
    print("=" * 80)
    print()

    cmd = ["schtasks", "/Query", "/TN", TASK_NAME, "/FO", "LIST", "/V"]
    success, output = run_command(cmd)

    if success:
        print(output)

        # Parse output to show key info
        lines = output.split('\n')
        status = "Unknown"
        next_run = "Unknown"
        last_run = "Unknown"

        for line in lines:
            if "Status:" in line:
                status = line.split(':', 1)[1].strip()
            elif "Next Run Time:" in line:
                next_run = line.split(':', 1)[1].strip()
            elif "Last Run Time:" in line:
                last_run = line.split(':', 1)[1].strip()

        print()
        print("=" * 80)
        print("Quick Summary:")
        print(f"  Status: {status}")
        print(f"  Last Run: {last_run}")
        print(f"  Next Run: {next_run}")
        print("=" * 80)
    else:
        print(f"[WARNING] Task '{TASK_NAME}' not found or not accessible")
        print("[INFO] Run setup first: python {} setup".format(Path(__file__).name))

    return success


def run_now():
    """Run the sync manually right now"""
    print("=" * 80)
    print("EDINET Daily Sync - Manual Run")
    print("=" * 80)
    print()
    print(f"Starting sync at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}...")
    print()

    cmd = [sys.executable, str(SCRIPT_PATH)]
    success, _ = run_command(cmd, capture=False)

    if success:
        print()
        print("[SUCCESS] Sync completed")
    else:
        print()
        print("[ERROR] Sync failed - check logs")

    return success


def show_logs():
    """Show recent log files"""
    print("=" * 80)
    print("EDINET Daily Sync - Recent Logs")
    print("=" * 80)
    print()

    if not LOG_DIR.exists():
        print(f"[INFO] No log directory found: {LOG_DIR}")
        return

    log_files = sorted(LOG_DIR.glob("edinet_daily_sync_*.log"), reverse=True)

    if not log_files:
        print("[INFO] No log files found")
        return

    print(f"Found {len(log_files)} log file(s):")
    print()

    for i, log_file in enumerate(log_files[:10], 1):  # Show last 10
        size_kb = log_file.stat().st_size / 1024
        modified = datetime.fromtimestamp(log_file.stat().st_mtime)
        print(f"{i}. {log_file.name}")
        print(f"   Size: {size_kb:.1f} KB")
        print(f"   Modified: {modified.strftime('%Y-%m-%d %H:%M:%S')}")
        print()

    print("To view latest log:")
    print(f"  type {log_files[0]}")
    print()


def remove_task():
    """Remove the scheduled task"""
    print(f"Removing scheduled task: {TASK_NAME}...")
    confirm = input("Are you sure? (yes/no): ").strip().lower()

    if confirm != 'yes':
        print("[INFO] Cancelled")
        return False

    cmd = ["schtasks", "/Delete", "/TN", TASK_NAME, "/F"]
    success, output = run_command(cmd)

    if success:
        print("[SUCCESS] Scheduled task removed")

        # Also remove wrapper batch file
        batch_file = BASE_DIR / "claude_2025-10-26_run_daily_sync.bat"
        if batch_file.exists():
            batch_file.unlink()
            print(f"[INFO] Removed wrapper: {batch_file.name}")
    else:
        print("[ERROR] Failed to remove task")
        print(output)

    return success


def show_help():
    """Show help message"""
    print("""
EDINET Daily Sync Control CLI

Usage:
  python claude_2025-10-26_edinet_control.py <command>

Commands:
  setup     - Create scheduled task (runs daily at midnight JST)
  start     - Enable scheduled task
  stop      - Disable scheduled task
  status    - Check task status and schedule
  run       - Run sync manually right now (bypass schedule)
  logs      - Show recent log files
  remove    - Delete scheduled task completely

Examples:
  # First time setup
  python claude_2025-10-26_edinet_control.py setup

  # Check if running
  python claude_2025-10-26_edinet_control.py status

  # Temporarily stop
  python claude_2025-10-26_edinet_control.py stop

  # Resume automatic sync
  python claude_2025-10-26_edinet_control.py start

  # Run sync now (doesn't wait for midnight)
  python claude_2025-10-26_edinet_control.py run

  # View logs
  python claude_2025-10-26_edinet_control.py logs

System:
  Task Name: {TASK_NAME}
  Schedule: Daily at 00:00 (midnight JST)
  Script: {SCRIPT_PATH.name}

The sync process:
  1. Checks database for latest data
  2. If data >1 year old, searches EDINET for new reports
  3. Downloads new securities reports
  4. Imports to PostgreSQL database
  5. Logs everything to logs/edinet_daily_sync_YYYYMMDD.log
""")


def main():
    """Main CLI entry point"""
    if len(sys.argv) < 2:
        show_help()
        return

    command = sys.argv[1].lower()

    commands = {
        'setup': setup_task,
        'start': start_task,
        'stop': stop_task,
        'status': check_status,
        'run': run_now,
        'logs': show_logs,
        'remove': remove_task,
        'help': show_help,
        '--help': show_help,
        '-h': show_help
    }

    if command in commands:
        commands[command]()
    else:
        print(f"[ERROR] Unknown command: {command}")
        print()
        show_help()


if __name__ == "__main__":
    main()
