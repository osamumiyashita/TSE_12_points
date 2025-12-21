#!/usr/bin/env python3
"""
Check Excel schema in EDINET database
"""

import psycopg2
from psycopg2 import sql
import json

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

def check_excel_schema():
    """Check the Excel schema structure and data"""

    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print("Successfully connected to database!")
        print("=" * 100)

        # 1. Check excel.roic_wacc_ranking structure
        print("\nTABLE STRUCTURE: excel.roic_wacc_ranking")
        print("-" * 100)

        cursor.execute("""
            SELECT
                column_name,
                data_type,
                character_maximum_length,
                numeric_precision,
                numeric_scale,
                is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'excel'
            AND table_name = 'roic_wacc_ranking'
            ORDER BY ordinal_position
        """)

        columns = cursor.fetchall()
        print(f"Total columns: {len(columns)}")
        print("\nKey columns:")

        important_cols = [
            'securities_code', 'company_name', 'lean_roic', 'wacc',
            'pbr', 'upside', 'ranking', 'value_creation_ratio'
        ]

        for col in columns:
            col_name = col[0]
            if col_name in important_cols:
                data_type = col[1]
                if col[2]:  # character max length
                    data_type += f"({col[2]})"
                elif col[3]:  # numeric precision
                    if col[4]:  # numeric scale
                        data_type += f"({col[3]},{col[4]})"
                    else:
                        data_type += f"({col[3]})"
                nullable = "NULL" if col[5] == "YES" else "NOT NULL"
                print(f"  - {col_name:30} {data_type:20} {nullable}")

        # 2. Get row count and sample data
        print("\nDATA SUMMARY")
        print("-" * 100)

        cursor.execute("SELECT COUNT(*) FROM excel.roic_wacc_ranking")
        count = cursor.fetchone()[0]
        print(f"Total records: {count}")

        # 3. Get top 10 companies by ranking
        print("\nTOP 10 COMPANIES BY RANKING")
        print("-" * 100)

        cursor.execute("""
            SELECT
                securities_code,
                company_name,
                lean_roic,
                wacc,
                pbr,
                upside,
                ranking
            FROM excel.roic_wacc_ranking
            WHERE ranking IS NOT NULL
            ORDER BY ranking
            LIMIT 10
        """)

        rows = cursor.fetchall()
        print(f"{'Code':8} | {'Company':30} | {'ROIC':8} | {'WACC':8} | {'PBR':8} | {'Upside':10} | {'Rank':6}")
        print("-" * 100)

        for row in rows:
            code, name, roic, wacc_val, pbr_val, upside_val, rank = row

            # Format numeric values
            roic_str = f"{roic:.2f}" if roic else "N/A"
            wacc_str = f"{wacc_val:.2f}" if wacc_val else "N/A"
            pbr_str = f"{pbr_val:.2f}" if pbr_val else "N/A"
            upside_str = f"{upside_val:.2f}" if upside_val else "N/A"
            rank_str = str(rank) if rank else "N/A"
            name_str = (name[:27] + "...") if name and len(name) > 30 else (name or "N/A")

            print(f"{code:8} | {name_str:30} | {roic_str:8} | {wacc_str:8} | {pbr_str:8} | {upside_str:10} | {rank_str:6}")

        # 4. Check history table
        print("\nHISTORY TABLE: excel.roic_wacc_ranking_history")
        print("-" * 100)

        cursor.execute("SELECT COUNT(*) FROM excel.roic_wacc_ranking_history")
        hist_count = cursor.fetchone()[0]
        print(f"Total history records: {hist_count}")

        cursor.execute("""
            SELECT DISTINCT snapshot_date, COUNT(*) as record_count
            FROM excel.roic_wacc_ranking_history
            GROUP BY snapshot_date
            ORDER BY snapshot_date DESC
            LIMIT 5
        """)

        snapshots = cursor.fetchall()
        if snapshots:
            print("\nRecent snapshots:")
            for date, cnt in snapshots:
                print(f"  - {date}: {cnt} records")
        else:
            print("No history snapshots found")

        # 5. Check relationships with other schemas
        print("\nRELATIONSHIPS WITH OTHER TABLES")
        print("-" * 100)

        # Check if securities_code exists in edinet_master
        cursor.execute("""
            SELECT COUNT(DISTINCT r.securities_code)
            FROM excel.roic_wacc_ranking r
            WHERE EXISTS (
                SELECT 1 FROM public.edinet_master m
                WHERE m.securities_code = r.securities_code
            )
        """)

        matched = cursor.fetchone()[0]
        print(f"Companies matched with edinet_master: {matched}/{count}")

        # Close connection
        cursor.close()
        conn.close()

        print("\nAnalysis complete!")

    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_excel_schema()