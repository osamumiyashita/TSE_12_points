#!/usr/bin/env python3
"""
Create Quarterly ROIC Tables in Database
"""

import psycopg2
import sys

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

def create_tables():
    """Create the quarterly ROIC tables"""

    print("Connecting to database...")
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("Connected successfully!")

        # Read SQL file
        sql_file = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\create_quarterly_roic_complete_tables.sql"

        print(f"Reading SQL file: {sql_file}")
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # Split by semicolons and execute each statement
        statements = sql_content.split(';')

        success_count = 0
        error_count = 0

        for i, statement in enumerate(statements, 1):
            statement = statement.strip()
            if not statement:
                continue

            try:
                # Show progress
                if 'CREATE TABLE' in statement:
                    if 'column_mapping' in statement:
                        print(f"\n{i}. Creating column_mapping table...")
                    elif 'quarterly_roic_history' in statement:
                        print(f"\n{i}. Creating quarterly_roic_history table...")
                    elif 'quarterly_roic_data' in statement:
                        print(f"\n{i}. Creating quarterly_roic_data table...")
                elif 'INSERT INTO excel.column_mapping' in statement:
                    print(f"\n{i}. Inserting column mappings...")
                elif 'CREATE INDEX' in statement:
                    print(f"{i}. Creating index...")
                elif 'CREATE OR REPLACE FUNCTION' in statement:
                    print(f"\n{i}. Creating function...")
                elif 'CREATE OR REPLACE VIEW' in statement:
                    print(f"\n{i}. Creating view...")
                elif 'COMMENT ON' in statement:
                    print(f"{i}. Adding comment...")
                elif 'GRANT' in statement:
                    print(f"{i}. Granting permissions...")

                cursor.execute(statement + ';')
                success_count += 1

            except psycopg2.Error as e:
                if 'already exists' in str(e):
                    print(f"   - Already exists, skipping")
                else:
                    print(f"   - Error: {e}")
                    error_count += 1

        # Commit all changes
        conn.commit()

        print("\n" + "="*60)
        print(f"Execution completed!")
        print(f"  - Successful statements: {success_count}")
        print(f"  - Errors: {error_count}")

        # Verify tables were created
        print("\nVerifying tables...")
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'excel'
            AND table_name LIKE 'quarterly_roic%'
            ORDER BY table_name
        """)
        tables = cursor.fetchall()

        print(f"\nCreated tables in excel schema:")
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM excel.{table[0]}")
            count = cursor.fetchone()[0]
            print(f"  - excel.{table[0]}: {count} records")

        # Check column mapping
        cursor.execute("SELECT COUNT(*) FROM excel.column_mapping")
        mapping_count = cursor.fetchone()[0]
        print(f"  - excel.column_mapping: {mapping_count} mappings")

        cursor.close()
        conn.close()

        print("\nTables created successfully!")
        return True

    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = create_tables()
    sys.exit(0 if success else 1)