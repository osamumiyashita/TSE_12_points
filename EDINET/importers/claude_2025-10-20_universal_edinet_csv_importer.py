#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Universal EDINET CSV Importer for PostgreSQL Database
Automatically extracts company information from EDINET CSV filenames and imports data

Usage:
    python claude_2025-10-20_universal_edinet_csv_importer.py "path/to/your/file.csv"

Or import multiple files:
    python claude_2025-10-20_universal_edinet_csv_importer.py "file1.csv" "file2.csv" "file3.csv"
"""

import pandas as pd
import psycopg2
from psycopg2 import sql
from datetime import datetime
import os
import sys
import io
import re
import argparse
from typing import Tuple, Optional, List

# Set stdout encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

class EDINETImporter:
    """Universal EDINET CSV Importer"""

    def __init__(self, db_config: dict):
        """Initialize the importer with database configuration"""
        self.db_config = db_config
        self.connection = None

    def connect(self) -> bool:
        """Connect to the PostgreSQL database"""
        try:
            self.connection = psycopg2.connect(**self.db_config)
            print(f"✓ Connected to PostgreSQL database: {self.db_config['database']}")
            return True
        except Exception as e:
            print(f"✗ Failed to connect to database: {e}")
            print("\n⚠ Database Connection Help:")
            print("  1. Make sure PostgreSQL container is running:")
            print("     docker ps | grep edinet_postgres")
            print("\n  2. If not running, start it with:")
            print('     cd "G:\\OneDrive - ジェイ・フェニックス・リサーチ株式会社\\ドキュメント\\edinet\\postgreSQL"')
            print("     docker-compose -f claude_2025-01-13_docker-compose.yml up -d")
            return False

    def disconnect(self):
        """Close the database connection"""
        if self.connection:
            self.connection.close()
            print("✓ Database connection closed")

    @staticmethod
    def extract_info_from_filename(filepath: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        """
        Extract EDINET code, fiscal year end, and submission date from filename

        Expected format: jpcrp030000-asr-001_E12345-000_2025-03-31_01_2025-06-24.csv
        """
        filename = os.path.basename(filepath)

        # Pattern to match EDINET code (E followed by 5 digits)
        edinet_pattern = r'_([E]\d{5})-\d+'
        edinet_match = re.search(edinet_pattern, filename)
        edinet_code = edinet_match.group(1) if edinet_match else None

        # Pattern to match dates (YYYY-MM-DD)
        date_pattern = r'(\d{4}-\d{2}-\d{2})'
        dates = re.findall(date_pattern, filename)

        fiscal_year_end = dates[0] if len(dates) > 0 else None
        submission_date = dates[1] if len(dates) > 1 else None

        return edinet_code, fiscal_year_end, submission_date

    def create_tables(self):
        """Create necessary tables if they don't exist"""
        create_companies_sql = """
        CREATE TABLE IF NOT EXISTS companies (
            edinet_code VARCHAR(10) PRIMARY KEY,
            company_name VARCHAR(255),
            company_name_en VARCHAR(255),
            securities_code VARCHAR(10),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """

        create_reports_sql = """
        CREATE TABLE IF NOT EXISTS financial_reports (
            id SERIAL PRIMARY KEY,
            edinet_code VARCHAR(10),
            fiscal_year_end DATE,
            submission_date DATE,
            element_id TEXT,
            element_name_jp TEXT,
            period_type TEXT,
            period_label_jp TEXT,
            context_ref TEXT,
            unit_ref TEXT,
            unit_type TEXT,
            decimals VARCHAR(10),
            value TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (edinet_code) REFERENCES companies(edinet_code)
        );

        CREATE INDEX IF NOT EXISTS idx_financial_reports_edinet_code ON financial_reports(edinet_code);
        CREATE INDEX IF NOT EXISTS idx_financial_reports_fiscal_year_end ON financial_reports(fiscal_year_end);
        CREATE INDEX IF NOT EXISTS idx_financial_reports_element_id ON financial_reports(element_id);
        """

        with self.connection.cursor() as cursor:
            cursor.execute(create_companies_sql)
            cursor.execute(create_reports_sql)
            self.connection.commit()
            print("✓ Database tables verified/created")

    def extract_company_info_from_data(self, df: pd.DataFrame) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        """Extract company name and securities code from the data itself"""
        company_name_jp = None
        company_name_en = None
        securities_code = None

        # Search for company name in common EDINET elements
        name_elements = [
            'jpcrp_cor:CompanyNameCoverPage',
            'jpcrp_cor:FilerNameInJapaneseDEI',
            'jpdei_cor:FilerNameInJapaneseDEI'
        ]

        name_en_elements = [
            'jpcrp_cor:CompanyNameInEnglishCoverPage',
            'jpcrp_cor:FilerNameInEnglishDEI',
            'jpdei_cor:FilerNameInEnglishDEI'
        ]

        # Search for securities code
        code_element = 'jpdei_cor:SecurityCodeDEI'

        # Search for Japanese name
        for element in name_elements:
            matches = df[df['element_id'] == element]
            if not matches.empty:
                value = matches.iloc[0]['value']
                if pd.notna(value) and value != '－':
                    company_name_jp = value
                    break

        # Search for English name
        for element in name_en_elements:
            matches = df[df['element_id'] == element]
            if not matches.empty:
                value = matches.iloc[0]['value']
                if pd.notna(value) and value != '－':
                    company_name_en = value
                    break

        # Search for securities code
        code_matches = df[df['element_id'] == code_element]
        if not code_matches.empty:
            value = code_matches.iloc[0]['value']
            if pd.notna(value) and value != '－':
                # Remove trailing 0 from 5-digit codes (e.g., 31850 -> 3185)
                # This is the practical format used in Japan
                securities_code = str(value)
                if len(securities_code) == 5 and securities_code.endswith('0'):
                    securities_code = securities_code[:4]

        return company_name_jp, company_name_en, securities_code

    def ensure_company_exists(self, edinet_code: str, df: pd.DataFrame = None) -> bool:
        """Ensure company exists in the companies table"""
        with self.connection.cursor() as cursor:
            cursor.execute("SELECT company_name, securities_code FROM companies WHERE edinet_code = %s", (edinet_code,))
            result = cursor.fetchone()

            if not result:
                # Try to extract company info from the data
                company_name_jp = f"Company {edinet_code}"
                company_name_en = f"Company {edinet_code}"
                securities_code = None

                if df is not None:
                    extracted_jp, extracted_en, extracted_code = self.extract_company_info_from_data(df)
                    if extracted_jp:
                        company_name_jp = extracted_jp
                    if extracted_en:
                        company_name_en = extracted_en
                    if extracted_code:
                        securities_code = extracted_code

                print(f"  ℹ Adding new company: {company_name_jp}")
                if securities_code:
                    print(f"  📊 Securities Code: {securities_code}")

                cursor.execute("""
                    INSERT INTO companies (edinet_code, company_name, company_name_en, securities_code)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (edinet_code) DO NOTHING
                """, (edinet_code, company_name_jp, company_name_en, securities_code))
                self.connection.commit()
                print(f"  ✓ Added {company_name_jp} ({company_name_en}) to companies table")
            else:
                company_name = result[0]
                existing_code = result[1] if len(result) > 1 else None

                # Update securities code if we found one and it's not set
                if df is not None and not existing_code:
                    _, _, extracted_code = self.extract_company_info_from_data(df)
                    if extracted_code:
                        cursor.execute("""
                            UPDATE companies
                            SET securities_code = %s, updated_at = CURRENT_TIMESTAMP
                            WHERE edinet_code = %s
                        """, (extracted_code, edinet_code))
                        self.connection.commit()
                        print(f"  ✓ Updated securities code to {extracted_code} for {company_name}")
                        return True

                print(f"  ✓ Company found: {company_name}" + (f" (Code: {existing_code})" if existing_code else ""))
        return True

    @staticmethod
    def read_csv_with_encoding_detection(filepath: str) -> pd.DataFrame:
        """Try different encodings to read the CSV file"""
        encodings = ['utf-16', 'utf-16-le', 'utf-16-be', 'utf-8-sig', 'shift-jis', 'cp932', 'utf-8']

        for encoding in encodings:
            try:
                df = pd.read_csv(filepath, encoding=encoding, sep='\t')
                print(f"  ✓ Successfully read with encoding: {encoding}")
                return df
            except Exception:
                continue

        raise ValueError(f"Could not read file with any encoding: {filepath}")

    def check_existing_data(self, edinet_code: str, fiscal_year_end: str) -> int:
        """Check if data for this fiscal year already exists"""
        with self.connection.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) FROM edinet.financial_data_jp
                WHERE edinet_code = %s AND fiscal_year_end = %s
            """, (edinet_code, fiscal_year_end))

            return cursor.fetchone()[0]

    def delete_existing_data(self, edinet_code: str, fiscal_year_end: str):
        """Delete existing data for this fiscal year"""
        with self.connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM edinet.financial_data_jp
                WHERE edinet_code = %s AND fiscal_year_end = %s
            """, (edinet_code, fiscal_year_end))
            self.connection.commit()
            print(f"  ✓ Deleted existing data for fiscal year {fiscal_year_end}")

    def import_csv_file(self, csv_path: str, replace_existing: bool = False) -> bool:
        """
        Import a single CSV file into the database

        Args:
            csv_path: Path to the CSV file
            replace_existing: If True, replace existing data without asking
        """
        print(f"\n{'='*60}")
        print(f"Processing: {os.path.basename(csv_path)}")
        print(f"{'='*60}")

        # Check if file exists
        if not os.path.exists(csv_path):
            print(f"✗ Error: File not found: {csv_path}")
            return False

        # Extract information from filename
        edinet_code, fiscal_year_end, submission_date = self.extract_info_from_filename(csv_path)

        if not edinet_code:
            print("✗ Error: Could not extract EDINET code from filename")
            print("  Expected format: jpcrp030000-asr-001_E12345-000_2025-03-31_01_2025-06-24.csv")
            return False

        print(f"📊 File Information:")
        print(f"  EDINET Code: {edinet_code}")
        print(f"  Fiscal Year End: {fiscal_year_end}")
        print(f"  Submission Date: {submission_date}")

        # Read CSV file first to extract company info
        try:
            df = self.read_csv_with_encoding_detection(csv_path)
            print(f"  ✓ Read {len(df)} rows from CSV file")
        except Exception as e:
            print(f"✗ Error reading file: {e}")
            return False

        # Clean column names - Map Japanese CSV columns to English database columns
        expected_columns = 9
        if len(df.columns) != expected_columns:
            print(f"⚠ Warning: Expected {expected_columns} columns, found {len(df.columns)}")

        # Japanese to English column mapping
        column_mapping = {
            '要素ID': 'element_id',
            '項目名': 'item_name_jp',
            'コンテキストID': 'context_id',
            '相対年度': 'relative_year',
            '連結・個別': 'consolidated_individual',
            '期間・時点': 'period_instant',
            'ユニットID': 'unit_id',
            '単位': 'unit',
            '値': 'value'
        }

        # If columns are already in Japanese, rename them
        if '要素ID' in df.columns or len(df.columns) == 9:
            # Temporarily assign Japanese names if not already set
            if '要素ID' not in df.columns:
                df.columns = ['要素ID', '項目名', 'コンテキストID', '相対年度',
                              '連結・個別', '期間・時点', 'ユニットID', '単位', '値'][:len(df.columns)]
            # Now rename to English
            df.rename(columns=column_mapping, inplace=True)
            print(f"  ✓ Mapped Japanese columns to English database columns")
        else:
            # Fallback: assume English-style names already (for compatibility)
            df.columns = ['element_id', 'item_name_jp', 'context_id', 'relative_year',
                          'consolidated_individual', 'period_instant', 'unit_id', 'unit', 'value'][:len(df.columns)]

        # Ensure company exists (pass dataframe to extract company name)
        self.ensure_company_exists(edinet_code, df)

        # Check existing data
        existing_count = self.check_existing_data(edinet_code, fiscal_year_end)
        if existing_count > 0:
            print(f"\n⚠ Found {existing_count} existing records for fiscal year {fiscal_year_end}")

            if not replace_existing:
                response = input("  Replace existing data? (y/n): ").lower()
                if response != 'y':
                    print("  ⏭ Skipping import to preserve existing data")
                    return True

            self.delete_existing_data(edinet_code, fiscal_year_end)

        # Add metadata columns (df was already read earlier)
        df['edinet_code'] = edinet_code
        df['fiscal_year_end'] = fiscal_year_end
        df['submission_date'] = submission_date

        # Extract company_code (securities code) from data
        df['company_code'] = None
        code_element = 'jpdei_cor:SecurityCodeDEI'
        code_matches = df[df['element_id'] == code_element]
        if not code_matches.empty:
            value = code_matches.iloc[0]['value']
            if pd.notna(value) and value != '－':
                securities_code = str(value)
                if len(securities_code) == 5 and securities_code.endswith('0'):
                    securities_code = securities_code[:4]
                df['company_code'] = securities_code

        # Get source filename
        source_filename = os.path.basename(csv_path)
        df['source_file'] = source_filename

        # Insert data into new table: edinet.financial_data_jp
        insert_sql = """
        INSERT INTO edinet.financial_data_jp
        (edinet_code, company_code, fiscal_year_end, submission_date,
         element_id, item_name_jp, context_id, relative_year,
         consolidated_individual, period_instant, unit_id, unit, value, source_file)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        records = 0
        failed = 0
        batch_size = 100

        print(f"\n📥 Importing to edinet.financial_data_jp in batches of {batch_size}...")

        for i in range(0, len(df), batch_size):
            batch = df.iloc[i:i+batch_size]
            for _, row in batch.iterrows():
                try:
                    with self.connection.cursor() as cursor:
                        cursor.execute(insert_sql, (
                            str(row['edinet_code'])[:10] if pd.notna(row['edinet_code']) else None,
                            str(row['company_code'])[:10] if pd.notna(row['company_code']) else None,
                            row['fiscal_year_end'],
                            row['submission_date'],
                            str(row['element_id']) if pd.notna(row['element_id']) else None,
                            str(row['item_name_jp']) if pd.notna(row['item_name_jp']) else None,
                            str(row['context_id']) if pd.notna(row['context_id']) else None,
                            str(row['relative_year']) if pd.notna(row['relative_year']) else None,
                            str(row['consolidated_individual']) if pd.notna(row['consolidated_individual']) else None,
                            str(row['period_instant']) if pd.notna(row['period_instant']) else None,
                            str(row['unit_id']) if pd.notna(row['unit_id']) else None,
                            str(row['unit']) if pd.notna(row['unit']) else None,
                            str(row['value']) if pd.notna(row['value']) else None,
                            str(row['source_file']) if pd.notna(row['source_file']) else None
                        ))
                        self.connection.commit()
                        records += 1
                except Exception as e:
                    self.connection.rollback()
                    failed += 1
                    if failed <= 3:
                        print(f"    ⚠ Error: {str(e)[:100]}")

            # Progress update
            if (i + batch_size) % 500 == 0 or i + batch_size >= len(df):
                progress = min(i + batch_size, len(df))
                percent = (progress / len(df)) * 100
                print(f"    Progress: {progress}/{len(df)} rows ({percent:.1f}%)")

        print(f"\n✅ Import Summary:")
        print(f"  • Records imported: {records}")
        if failed > 0:
            print(f"  • Failed records: {failed}")

        # Verify import
        self.verify_import(edinet_code, fiscal_year_end)

        return records > 0

    def verify_import(self, edinet_code: str, fiscal_year_end: str):
        """Verify the imported data and show sample metrics"""
        with self.connection.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) as total_records
                FROM edinet.financial_data_jp
                WHERE edinet_code = %s AND fiscal_year_end = %s
            """, (edinet_code, fiscal_year_end))

            total = cursor.fetchone()[0]
            print(f"\n📈 Verification Results:")
            print(f"  Total records in database: {total}")

            # Sample key metrics
            print("\n  Sample Financial Metrics:")

            metrics = [
                ('jppfs_cor:NetSales', 'Net Sales (売上高)'),
                ('jpcrp_cor:RevenueIFRSSummaryOfBusinessResults', 'Revenue IFRS (売上高IFRS)'),
                ('jppfs_cor:OperatingIncome', 'Operating Income (営業利益)'),
                ('jppfs_cor:OrdinaryIncome', 'Ordinary Income (経常利益)'),
                ('jppfs_cor:ProfitLoss', 'Net Income (当期純利益)'),
                ('jpcrp_cor:ProfitLossBeforeTaxIFRSSummaryOfBusinessResults', 'Profit Before Tax IFRS'),
                ('jppfs_cor:TotalAssets', 'Total Assets (資産合計)'),
                ('jpcrp_cor:TotalAssetsIFRSSummaryOfBusinessResults', 'Total Assets IFRS'),
                ('jppfs_cor:NetAssets', 'Net Assets (純資産)'),
                ('jpcrp_cor:EquityAttributableToOwnersOfParentIFRSSummaryOfBusinessResults', 'Equity IFRS')
            ]

            found_metrics = False
            for element_id, description in metrics:
                cursor.execute("""
                    SELECT value, unit_type
                    FROM financial_reports
                    WHERE edinet_code = %s
                      AND fiscal_year_end = %s
                      AND element_id = %s
                      AND (period_type LIKE '%CurrentYear%' OR period_type LIKE '%Instant%')
                    LIMIT 1
                """, (edinet_code, fiscal_year_end, element_id))

                result = cursor.fetchone()
                if result:
                    value, unit = result
                    if value and value != '':
                        print(f"    • {description}: {value} {unit if unit else ''}")
                        found_metrics = True

            if not found_metrics:
                print("    • No standard financial metrics found (may use different element IDs)")

def main():
    """Main function with command-line interface"""
    parser = argparse.ArgumentParser(
        description='Universal EDINET CSV Importer for PostgreSQL Database',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Import single file:
    python %(prog)s "C:\\Downloads\\jpcrp030000-asr-001_E12345-000_2025-03-31_01_2025-06-24.csv"

  Import multiple files:
    python %(prog)s "file1.csv" "file2.csv" "file3.csv"

  Replace existing data without asking:
    python %(prog)s --replace "file.csv"

  Import all CSV files in a directory:
    python %(prog)s "C:\\Downloads\\XBRL_TO_CSV\\*.csv"
        """
    )

    parser.add_argument('files', nargs='+', help='CSV file path(s) to import')
    parser.add_argument('--replace', '-r', action='store_true',
                        help='Replace existing data without asking')
    parser.add_argument('--company-name', '-n', type=str,
                        help='Set company name for new EDINET codes')

    args = parser.parse_args()

    # Expand wildcards if present
    import glob
    all_files = []
    for pattern in args.files:
        if '*' in pattern or '?' in pattern:
            matched_files = glob.glob(pattern)
            all_files.extend(matched_files)
        else:
            all_files.append(pattern)

    if not all_files:
        print("✗ No files found to import")
        return 1

    print("=" * 60)
    print("🏦 Universal EDINET CSV Importer")
    print("=" * 60)
    print(f"Files to import: {len(all_files)}")

    # Create importer
    importer = EDINETImporter(DB_CONFIG)

    # Connect to database
    if not importer.connect():
        return 1

    try:
        # Create tables
        importer.create_tables()

        # Import each file
        success_count = 0
        failed_files = []

        for file_path in all_files:
            try:
                if importer.import_csv_file(file_path, args.replace):
                    success_count += 1
                else:
                    failed_files.append(file_path)
            except Exception as e:
                print(f"\n✗ Failed to import {os.path.basename(file_path)}: {e}")
                failed_files.append(file_path)

        # Final summary
        print("\n" + "=" * 60)
        print("📊 Final Import Summary")
        print("=" * 60)
        print(f"✅ Successfully imported: {success_count}/{len(all_files)} files")

        if failed_files:
            print(f"\n❌ Failed imports ({len(failed_files)}):")
            for file in failed_files:
                print(f"  • {os.path.basename(file)}")

        return 0 if not failed_files else 1

    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        importer.disconnect()

if __name__ == "__main__":
    # If no command-line arguments, allow interactive usage
    if len(sys.argv) == 1:
        print("=" * 60)
        print("🏦 Universal EDINET CSV Importer - Interactive Mode")
        print("=" * 60)

        file_path = input("\nEnter CSV file path (or drag & drop file here): ").strip().strip('"')

        if file_path:
            sys.argv.extend([file_path])
            sys.exit(main())
        else:
            print("✗ No file path provided")
            sys.exit(1)
    else:
        sys.exit(main())