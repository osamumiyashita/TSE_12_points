#!/usr/bin/env python3
"""
Test Import - Import first 10 rows only
"""

import openpyxl
import psycopg2
from datetime import datetime
import json

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

# Excel file path
EXCEL_FILE = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\3000_tool\9000_GCC9BOX\GCC9BOX.xlsm"

def test_import():
    """Test import with first 10 rows"""

    print("TEST IMPORT - First 10 rows only")
    print("="*60)

    # Open Excel
    print("Opening Excel file...")
    wb = openpyxl.load_workbook(EXCEL_FILE, read_only=True, data_only=True)

    # Get timestamp
    data_date = datetime(2025, 11, 28).date()  # Use fixed date for testing
    if 'trading' in wb.sheetnames:
        ws_trading = wb['trading']
        ts = ws_trading['D2'].value
        if isinstance(ts, datetime):
            data_date = ts.date()

    print(f"Data date: {data_date}")

    # Get sheet
    ws = wb['ROIC_P__2__QTR_org']
    print(f"Sheet found: {ws.max_row} rows x {ws.max_column} columns")

    # Connect to database
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("Connected to database")

    try:
        # Process first 10 data rows
        print("\nProcessing first 10 companies:")
        print("-"*60)

        successful = 0
        for row_idx in range(2, 12):  # Rows 2-11
            # Get data
            code = ws.cell(row=row_idx, column=1).value
            company = ws.cell(row=row_idx, column=2).value

            if not code:
                continue

            # Look for key columns by position (based on earlier analysis)
            # Column 203 should be ROIC-0
            # Column 235 should be 売上高-0
            roic_val = ws.cell(row=row_idx, column=203).value if ws.max_column >= 203 else None
            sales_val = ws.cell(row=row_idx, column=235).value if ws.max_column >= 235 else None

            # Convert to appropriate types
            roic_num = float(roic_val) if roic_val and isinstance(roic_val, (int, float)) else None
            sales_num = float(sales_val) if sales_val and isinstance(sales_val, (int, float)) else None

            print(f"  Row {row_idx}: Code={code}, Company={company[:20] if company else 'N/A'}")
            print(f"           ROIC={roic_num}, Sales={sales_num}")

            # Insert to database
            cursor.execute("""
                INSERT INTO excel.quarterly_roic_data (
                    securities_code, company_name_jp,
                    roic_0q, sales_0q,
                    additional_metrics, data_date
                ) VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (securities_code, data_date) DO UPDATE SET
                    company_name_jp = EXCLUDED.company_name_jp,
                    roic_0q = EXCLUDED.roic_0q,
                    sales_0q = EXCLUDED.sales_0q,
                    updated_at = CURRENT_TIMESTAMP
            """, (
                str(code),
                str(company) if company else None,
                roic_num,
                sales_num,
                json.dumps({"test": True}),
                data_date
            ))

            successful += 1

        conn.commit()
        print(f"\nSuccessfully imported {successful} records")

        # Verify
        cursor.execute("SELECT COUNT(*) FROM excel.quarterly_roic_data")
        count = cursor.fetchone()[0]
        print(f"Total records in database: {count}")

        # Show imported data
        print("\nImported data:")
        cursor.execute("""
            SELECT securities_code, company_name_jp, roic_0q, sales_0q, data_date
            FROM excel.quarterly_roic_data
            ORDER BY securities_code
            LIMIT 10
        """)

        results = cursor.fetchall()
        for row in results:
            print(f"  {row[0]} | {row[1][:20] if row[1] else 'N/A':20} | ROIC={row[2]} | Sales={row[3]} | Date={row[4]}")

        print("\nTest import successful!")
        return True

    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        cursor.close()
        conn.close()
        wb.close()

if __name__ == "__main__":
    test_import()