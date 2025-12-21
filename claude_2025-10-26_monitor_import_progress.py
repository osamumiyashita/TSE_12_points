#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Monitor CSV Import Progress
CSVインポートの進行状況をモニタリング

This script monitors the current import progress by:
1. Checking the import_log table
2. Counting records in financial_data table
3. Displaying statistics and progress

Created: 2025-10-26
"""

import psycopg2
import sys
import io
from datetime import datetime
from tabulate import tabulate

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

def monitor_import_progress():
    """Monitor and display import progress"""

    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print("=" * 80)
        print("EDINET CSV IMPORT PROGRESS MONITOR")
        print("=" * 80)
        print(f"Checked at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()

        # 1. Check total records in financial_data
        cursor.execute("""
            SELECT COUNT(*) as total_records,
                   COUNT(DISTINCT company_code) as unique_companies,
                   COUNT(DISTINCT source_file) as unique_files
            FROM edinet.financial_data
        """)

        result = cursor.fetchone()
        total_records = result[0]
        unique_companies = result[1]
        unique_files = result[2]

        print("📊 FINANCIAL DATA TABLE STATUS:")
        print("-" * 60)
        print(f"  Total records imported: {total_records:,}")
        print(f"  Unique companies: {unique_companies}")
        print(f"  Unique source files: {unique_files}")
        print()

        # 2. Check recent imports from import_log
        print("📋 RECENT IMPORT ACTIVITY (Last 10):")
        print("-" * 60)

        cursor.execute("""
            SELECT
                company_code,
                records_imported,
                records_skipped,
                import_status,
                completed_at,
                duration_seconds
            FROM edinet.import_log
            WHERE completed_at IS NOT NULL
            ORDER BY completed_at DESC
            LIMIT 10
        """)

        recent_imports = cursor.fetchall()

        if recent_imports:
            import_data = []
            for company, imported, skipped, status, completed, duration in recent_imports:
                import_data.append([
                    company,
                    f"{imported:,}",
                    f"{skipped:,}",
                    status,
                    completed.strftime('%H:%M:%S') if completed else "",
                    f"{duration}s" if duration else ""
                ])

            print(tabulate(
                import_data,
                headers=["Company", "Imported", "Skipped", "Status", "Completed", "Duration"],
                tablefmt="grid"
            ))
        else:
            print("  No recent imports found")

        print()

        # 3. Check import statistics
        print("📈 IMPORT STATISTICS:")
        print("-" * 60)

        cursor.execute("""
            SELECT
                import_status,
                COUNT(*) as count,
                SUM(records_imported) as total_imported,
                SUM(records_skipped) as total_skipped,
                AVG(duration_seconds) as avg_duration
            FROM edinet.import_log
            WHERE import_status IS NOT NULL
            GROUP BY import_status
        """)

        stats = cursor.fetchall()

        stats_data = []
        for status, count, imported, skipped, avg_dur in stats:
            stats_data.append([
                status.upper(),
                count,
                f"{imported:,}" if imported else "0",
                f"{skipped:,}" if skipped else "0",
                f"{avg_dur:.1f}s" if avg_dur else "N/A"
            ])

        print(tabulate(
            stats_data,
            headers=["Status", "Count", "Total Imported", "Total Skipped", "Avg Duration"],
            tablefmt="grid"
        ))

        print()

        # 4. Check currently processing (if any)
        cursor.execute("""
            SELECT
                company_code,
                started_at
            FROM edinet.import_log
            WHERE completed_at IS NULL
            ORDER BY started_at DESC
            LIMIT 5
        """)

        processing = cursor.fetchall()

        if processing:
            print("⚙️  CURRENTLY PROCESSING:")
            print("-" * 60)
            for company, started in processing:
                duration = (datetime.now() - started).total_seconds() if started else 0
                print(f"  {company} - Running for {int(duration)}s")
            print()

        # 5. Estimate completion
        cursor.execute("""
            SELECT COUNT(DISTINCT company_code)
            FROM edinet.import_log
            WHERE import_status = 'success'
        """)

        processed_count = cursor.fetchone()[0]

        # Total directories is approximately 595 based on the import script
        total_dirs = 595
        remaining = total_dirs - processed_count

        if processed_count > 0:
            cursor.execute("""
                SELECT AVG(duration_seconds)
                FROM edinet.import_log
                WHERE import_status = 'success'
                AND duration_seconds IS NOT NULL
            """)

            avg_duration = cursor.fetchone()[0] or 2.0
            estimated_remaining_seconds = remaining * avg_duration
            estimated_remaining_minutes = int(estimated_remaining_seconds / 60)

            print("⏱️  PROGRESS ESTIMATE:")
            print("-" * 60)
            print(f"  Directories processed: {processed_count} / {total_dirs}")
            print(f"  Progress: {processed_count * 100 / total_dirs:.1f}%")
            print(f"  Remaining: {remaining} directories")
            print(f"  Estimated time remaining: {estimated_remaining_minutes} minutes")

        cursor.close()
        conn.close()

        print()
        print("=" * 80)
        print("✅ Monitoring complete")
        print("=" * 80)

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    monitor_import_progress()