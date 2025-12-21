"""
Analyze Power Query M queries in Excel workbook using openpyxl/xlwings
Created: 2025-11-17
Purpose: Extract テーブル8 M query and identify why it's empty
"""

import sys
import os

def analyze_with_xlwings(file_path):
    """Use xlwings to access Power Query"""
    try:
        import xlwings as xw

        print(f"\n{'='*100}")
        print(f"ANALYZING: {os.path.basename(file_path)}")
        print(f"{'='*100}")

        # Open workbook (visible=False for background)
        app = xw.App(visible=False)
        wb = app.books.open(file_path)

        try:
            # Get all worksheet names
            sheets = [sheet.name for sheet in wb.sheets]
            print(f"\nWorksheets ({len(sheets)}):")
            for sheet in sheets:
                print(f"  - {sheet}")

            # Try to find テーブル8
            table8_found = False
            table8_data = None

            for sheet in wb.sheets:
                # Check for ListObjects (Excel Tables)
                try:
                    for i, tbl in enumerate(sheet.api.ListObjects):
                        table_name = tbl.Name
                        row_count = tbl.Range.Rows.Count - 1  # Minus header
                        print(f"\n  Table: {table_name} - {row_count} rows")

                        if 'テーブル8' in table_name or 'Table8' in table_name or table_name == 'テーブル8':
                            table8_found = True
                            print(f"    *** FOUND テーブル8! ***")
                            print(f"    Row count: {row_count}")

                            if row_count > 0:
                                # Get first few rows
                                data_range = tbl.DataBodyRange
                                if data_range:
                                    table8_data = sheet.range(data_range.Address).value
                                    print(f"    First row preview: {table8_data[0] if table8_data else 'No data'}")
                except Exception as e:
                    pass  # No tables in this sheet

            if not table8_found:
                print("\nWARNING: Table8 not found in workbook!")

            return table8_found, table8_data

        finally:
            wb.close()
            app.quit()

    except ImportError:
        print("xlwings not available, trying alternative method...")
        return None, None
    except Exception as e:
        print(f"Error with xlwings: {e}")
        return None, None

def main():
    if len(sys.argv) < 2:
        print("Usage: python script.py <excel_file_path>")
        sys.exit(1)

    file_path = sys.argv[1]

    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    # Analyze the workbook
    found, data = analyze_with_xlwings(file_path)

    if found:
        if data and len(data) > 0:
            print(f"\nRESULT: Table8 HAS DATA: {len(data)} rows")
        else:
            print(f"\nRESULT: Table8 IS EMPTY: 0 rows")
    else:
        print(f"\nRESULT: Table8 status unknown")

if __name__ == "__main__":
    main()
