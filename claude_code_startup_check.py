#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code Startup Check Script
Checks if 24 hours have passed since last TODO generation and creates new ones if needed
This should be integrated into Claude Code startup or run periodically
Created: 2025-11-27
"""

import os
import sys
import datetime
import json
from pathlib import Path
import subprocess

class StartupTodoChecker:
    def __init__(self):
        """Initialize the startup checker."""
        self.base_path = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
        self.tracking_file = self.base_path / ".todo_generation_tracking.json"
        self.startup_log = self.base_path / "todo" / "automated" / "startup_check_log.txt"
        self.generator_script = self.base_path / "automated_todo_generator.py"

        # Ensure log directory exists
        self.startup_log.parent.mkdir(parents=True, exist_ok=True)

    def log_message(self, message: str):
        """Log a message with timestamp."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"

        print(log_entry)

        # Also write to log file
        with open(self.startup_log, 'a', encoding='utf-8') as f:
            f.write(log_entry + '\n')

    def get_last_run_info(self) -> dict:
        """Get information about the last TODO generation run."""
        if not self.tracking_file.exists():
            self.log_message("No tracking file found. First run detected.")
            return None

        try:
            with open(self.tracking_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data
        except Exception as e:
            self.log_message(f"Error reading tracking file: {e}")
            return None

    def hours_since_last_run(self) -> float:
        """Calculate hours since last run."""
        last_run = self.get_last_run_info()
        if not last_run:
            return float('inf')  # Force generation on first run

        last_timestamp = last_run.get('last_run_timestamp', 0)
        current_timestamp = datetime.datetime.now().timestamp()

        hours = (current_timestamp - last_timestamp) / 3600
        return hours

    def run_todo_generation(self):
        """Run the TODO generation script."""
        self.log_message("Running TODO generation script...")

        try:
            # Run the Python script
            result = subprocess.run(
                [sys.executable, str(self.generator_script)],
                capture_output=True,
                text=True,
                cwd=str(self.base_path)
            )

            if result.returncode == 0:
                self.log_message("[SUCCESS] TODO generation completed successfully")
                self.log_message(f"Output: {result.stdout}")
            else:
                self.log_message(f"[ERROR] TODO generation failed with code {result.returncode}")
                self.log_message(f"Error: {result.stderr}")

        except Exception as e:
            self.log_message(f"[ERROR] Exception running TODO generator: {e}")

    def check_and_generate(self):
        """Main method to check and generate TODOs if needed."""
        self.log_message("=" * 50)
        self.log_message("Claude Code Startup TODO Check")
        self.log_message("=" * 50)

        hours = self.hours_since_last_run()

        if hours == float('inf'):
            self.log_message("First run - generating TODO files...")
            self.run_todo_generation()
        elif hours >= 24:
            self.log_message(f"[OK] {hours:.1f} hours since last generation (>24h)")
            self.log_message("Generating new TODO files...")
            self.run_todo_generation()
        else:
            remaining = 24 - hours
            self.log_message(f"[INFO] {hours:.1f} hours since last generation")
            self.log_message(f"[WAIT] Next generation in {remaining:.1f} hours")

            # Show last generation info
            last_run = self.get_last_run_info()
            if last_run:
                last_time = datetime.datetime.fromisoformat(last_run['last_run'])
                next_time = last_time + datetime.timedelta(days=1)
                self.log_message(f"Last run: {last_time.strftime('%Y-%m-%d %H:%M')}")
                self.log_message(f"Next scheduled: {next_time.strftime('%Y-%m-%d %H:%M')}")

        self.log_message("=" * 50)

    def create_notification(self):
        """Create a notification file for Claude Code to display."""
        notification_file = self.base_path / "todo" / "automated" / "latest_generation_status.md"

        hours = self.hours_since_last_run()
        now = datetime.datetime.now()

        if hours == float('inf'):
            status = "[NEW] First Generation"
            message = "No previous TODO generation found. New files will be created."
        elif hours >= 24:
            status = "[OK] Generation Needed"
            message = f"It has been {hours:.1f} hours since the last generation."
        else:
            status = "[WAIT] Within 24-Hour Window"
            remaining = 24 - hours
            message = f"Next generation in {remaining:.1f} hours."

        content = f"""# TODO Generation Status
**Checked**: {now.strftime("%Y-%m-%d %H:%M:%S")}
**Status**: {status}

## Current Status
{message}

## Last Generation Info
"""

        last_run = self.get_last_run_info()
        if last_run:
            last_time = datetime.datetime.fromisoformat(last_run['last_run'])
            next_time = last_time + datetime.timedelta(days=1)

            content += f"""
- **Last Run**: {last_time.strftime("%Y-%m-%d %H:%M")}
- **Next Scheduled**: {next_time.strftime("%Y-%m-%d %H:%M")}
- **Files Created**: {len(last_run.get('files_created', []))}

### Files from Last Generation:
"""
            for file in last_run.get('files_created', []):
                content += f"- `{file}`\n"
        else:
            content += "\n*No previous generation found*\n"

        content += f"""
## Quick Actions
- Run manual generation: `python automated_todo_generator.py --force`
- Check status only: `python automated_todo_generator.py --check`
- View generation log: `todo\\automated\\generation_log_{now.strftime("%Y-%m-%d")}.txt`

---
*This file is updated each time Claude Code starts*
"""

        with open(notification_file, 'w', encoding='utf-8') as f:
            f.write(content)

        self.log_message(f"Status notification saved to: {notification_file}")

def main():
    """Main function to run startup check."""
    checker = StartupTodoChecker()

    # Run the check and generation if needed
    checker.check_and_generate()

    # Create status notification
    checker.create_notification()

    print("\n[DONE] Startup check complete!")
    print(f"Check the status at: todo\\automated\\latest_generation_status.md")

if __name__ == "__main__":
    main()