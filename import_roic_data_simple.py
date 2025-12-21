#!/usr/bin/env python3
"""
Import Quarterly ROIC Data from Excel - Simplified Version
"""

import openpyxl
import psycopg2
from datetime import datetime
import json
import sys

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

def get_timestamp_from_trading_sheet(wb):
    """Get the timestamp from trading!D2"""
    try:
        if 'trading' in wb.sheetnames:
            ws_trading = wb['trading']
            timestamp_value = ws_trading['D2'].value
            if isinstance(timestamp_value, datetime):
                return timestamp_value.date()
            elif timestamp_value:
                return datetime.strptime(str(timestamp_value), '%Y-%m-%d').date()
        return datetime.now().date()
    except Exception as e:
        print(f"Warning: Could not get timestamp from trading!D2: {e}")
        return datetime.now().date()

def import_excel_data():
    """Import data from Excel file to PostgreSQL"""

    print("="*60)
    print("Quarterly ROIC Data Import")
    print("="*60)

    print(f"\nOpening Excel file: {EXCEL_FILE}")
    wb = openpyxl.load_workbook(EXCEL_FILE, read_only=True, data_only=True)

    # Get timestamp
    data_date = get_timestamp_from_trading_sheet(wb)
    print(f"Data date from trading!D2: {data_date}")

    # Get the data sheet
    if 'ROIC_P__2__QTR_org' not in wb.sheetnames:
        print("ERROR: ROIC_P__2__QTR_org sheet not found!")
        wb.close()
        return False

    ws = wb['ROIC_P__2__QTR_org']
    print(f"Sheet dimensions: {ws.max_row} rows x {ws.max_column} columns")

    # Connect to database
    print("\nConnecting to database...")
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("Connected successfully!")

    try:
        # Archive current data to history
        print("\nArchiving current data to history...")
        cursor.execute("""
            INSERT INTO excel.quarterly_roic_history (
                snapshot_date, securities_code, company_name_jp,
                cash_deposits_0q, sales_0q, roic_0q,
                total_assets_0q, net_assets_0q,
                additional_metrics
            )
            SELECT
                %s, securities_code, company_name_jp,
                cash_deposits_0q, sales_0q, roic_0q,
                total_assets_0q, net_assets_0q,
                additional_metrics
            FROM excel.quarterly_roic_data
            ON CONFLICT (securities_code, snapshot_date) DO NOTHING
        """, (data_date,))
        archived = cursor.rowcount
        print(f"Archived {archived} records to history")

        # Clear current data
        cursor.execute("DELETE FROM excel.quarterly_roic_data")
        deleted = cursor.rowcount
        print(f"Cleared {deleted} records from current table")

        # Get headers
        print("\nReading headers...")
        headers = []
        for col_idx in range(1, min(246, ws.max_column + 1)):
            cell_value = ws.cell(row=1, column=col_idx).value
            headers.append(str(cell_value) if cell_value else f"col_{col_idx}")

        # Key column indices (0-based)
        col_map = {}
        for idx, header in enumerate(headers):
            col_map[header] = idx

        print(f"Found {len(headers)} columns")

        # Process data rows
        print("\nImporting data...")
        rows_processed = 0
        rows_skipped = 0
        batch_data = []

        for row_idx in range(2, min(ws.max_row + 1, 4021)):  # Process up to 4019 data rows
            # Get securities code
            code = ws.cell(row=row_idx, column=1).value
            if not code:
                rows_skipped += 1
                continue

            # Get key financial data
            company_name = ws.cell(row=row_idx, column=2).value

            # Find specific columns by header name
            cash_0q = None
            sales_0q = None
            roic_0q = None
            total_assets_0q = None
            net_assets_0q = None

            # Look for specific columns
            if '0期前現預金' in col_map:
                cash_0q = ws.cell(row=row_idx, column=col_map['0期前現預金'] + 1).value
            if '売上高-0' in col_map:
                sales_0q = ws.cell(row=row_idx, column=col_map['売上高-0'] + 1).value
            if 'ROIC-0' in col_map:
                roic_0q = ws.cell(row=row_idx, column=col_map['ROIC-0'] + 1).value
            if '0期前総資産' in col_map:
                total_assets_0q = ws.cell(row=row_idx, column=col_map['0期前総資産'] + 1).value
            if '0期前純資産' in col_map:
                net_assets_0q = ws.cell(row=row_idx, column=col_map['0期前純資産'] + 1).value

            # Collect all other data as JSON
            additional_data = {}
            for col_idx in range(1, min(246, ws.max_column + 1)):
                header = headers[col_idx - 1]
                cell_value = ws.cell(row=row_idx, column=col_idx).value

                if cell_value is not None:
                    # Convert datetime to string for JSON
                    if isinstance(cell_value, datetime):
                        additional_data[header] = cell_value.strftime('%Y-%m-%d')
                    elif isinstance(cell_value, (int, float)):
                        additional_data[header] = float(cell_value)
                    else:
                        additional_data[header] = str(cell_value)

            # Prepare row data
            batch_data.append((
                str(code),
                str(company_name) if company_name else None,
                float(cash_0q) if cash_0q and isinstance(cash_0q, (int, float)) else None,
                float(sales_0q) if sales_0q and isinstance(sales_0q, (int, float)) else None,
                float(roic_0q) if roic_0q and isinstance(roic_0q, (int, float)) else None,
                float(total_assets_0q) if total_assets_0q and isinstance(total_assets_0q, (int, float)) else None,
                float(net_assets_0q) if net_assets_0q and isinstance(net_assets_0q, (int, float)) else None,
                json.dumps(additional_data, ensure_ascii=False),
                data_date
            ))

            rows_processed += 1

            # Insert batch every 100 rows
            if len(batch_data) >= 100:
                cursor.executemany("""
                    INSERT INTO excel.quarterly_roic_data (
                        securities_code, company_name_jp,
                        cash_deposits_0q, sales_0q, roic_0q,
                        total_assets_0q, net_assets_0q,
                        additional_metrics, data_date
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (securities_code, data_date) DO UPDATE SET
                        company_name_jp = EXCLUDED.company_name_jp,
                        cash_deposits_0q = EXCLUDED.cash_deposits_0q,
                        sales_0q = EXCLUDED.sales_0q,
                        roic_0q = EXCLUDED.roic_0q,
                        total_assets_0q = EXCLUDED.total_assets_0q,
                        net_assets_0q = EXCLUDED.net_assets_0q,
                        additional_metrics = EXCLUDED.additional_metrics,
                        updated_at = CURRENT_TIMESTAMP
                """, batch_data)

                print(f"  Processed {rows_processed} rows...")
                batch_data = []

        # Insert remaining data
        if batch_data:
            cursor.executemany("""
                INSERT INTO excel.quarterly_roic_data (
                    securities_code, company_name_jp,
                    cash_deposits_0q, sales_0q, roic_0q,
                    total_assets_0q, net_assets_0q,
                    additional_metrics, data_date
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (securities_code, data_date) DO UPDATE SET
                    company_name_jp = EXCLUDED.company_name_jp,
                    cash_deposits_0q = EXCLUDED.cash_deposits_0q,
                    sales_0q = EXCLUDED.sales_0q,
                    roic_0q = EXCLUDED.roic_0q,
                    total_assets_0q = EXCLUDED.total_assets_0q,
                    net_assets_0q = EXCLUDED.net_assets_0q,
                    additional_metrics = EXCLUDED.additional_metrics,
                    updated_at = CURRENT_TIMESTAMP
            """, batch_data)

        # Commit transaction
        conn.commit()

        print("\n" + "="*60)
        print("Import completed successfully!")
        print("="*60)
        print(f"  - Rows processed: {rows_processed}")
        print(f"  - Rows skipped: {rows_skipped}")
        print(f"  - Data date: {data_date}")

        # Verify import
        cursor.execute("SELECT COUNT(*) FROM excel.quarterly_roic_data")
        total_count = cursor.fetchone()[0]
        print(f"  - Total records in current table: {total_count}")

        cursor.execute("SELECT COUNT(*) FROM excel.quarterly_roic_history WHERE snapshot_date = %s", (data_date,))
        history_count = cursor.fetchone()[0]
        print(f"  - Records in history for {data_date}: {history_count}")

        # Show sample data
        print("\nSample data (top 5 by ROIC):")
        cursor.execute("""
            SELECT securities_code, company_name_jp, roic_0q, sales_0q
            FROM excel.quarterly_roic_data
            WHERE roic_0q IS NOT NULL
            ORDER BY roic_0q DESC
            LIMIT 5
        """)

        samples = cursor.fetchall()
        print(f"  {'Code':8} | {'Company':30} | {'ROIC':10} | {'Sales':15}")
        print("  " + "-"*70)
        for code, name, roic, sales in samples:
            name_str = (name[:27] + "...") if name and len(name) > 30 else (name or "N/A")
            roic_str = f"{roic:.4f}" if roic else "N/A"
            sales_str = f"{sales:,.0f}" if sales else "N/A"
            print(f"  {code:8} | {name_str:30} | {roic_str:10} | {sales_str:15}")

        cursor.close()
        conn.close()
        wb.close()

        print("\nImport process completed!")
        print("\nNote: All 245 columns are stored - key metrics in dedicated columns,")
        print("      others in the 'additional_metrics' JSONB field for flexible querying.")

        return True

    except Exception as e:
        conn.rollback()
        print(f"\nError during import: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()
        if 'wb' in locals():
            wb.close()

if __name__ == "__main__":
    success = import_excel_data()
    sys.exit(0 if success else 1)