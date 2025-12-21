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

        # 1. Create column mapping table
        print("\n1. Creating column_mapping table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS excel.column_mapping (
                id SERIAL PRIMARY KEY,
                table_name VARCHAR(100) NOT NULL,
                column_name_en VARCHAR(100) NOT NULL,
                column_name_jp VARCHAR(100) NOT NULL,
                data_type VARCHAR(50),
                column_order INTEGER,
                description TEXT,
                CONSTRAINT unique_mapping UNIQUE (table_name, column_name_en)
            )
        """)
        print("   - Column mapping table created")

        # 2. Insert column mappings (simplified - just key columns for now)
        print("\n2. Inserting column mappings...")
        mappings = [
            ('quarterly_roic_data', 'securities_code', 'code', 'VARCHAR(10)', 1),
            ('quarterly_roic_data', 'company_name_jp', '日本語名称', 'VARCHAR(500)', 2),
            ('quarterly_roic_data', 'cash_deposits_0q', '0期前現預金', 'NUMERIC', 8),
            ('quarterly_roic_data', 'sales_0q', '売上高-0', 'NUMERIC', 235),
            ('quarterly_roic_data', 'roic_0q', 'ROIC-0', 'NUMERIC', 203),
        ]

        for mapping in mappings:
            cursor.execute("""
                INSERT INTO excel.column_mapping (table_name, column_name_en, column_name_jp, data_type, column_order)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (table_name, column_name_en) DO UPDATE
                SET column_name_jp = EXCLUDED.column_name_jp
            """, mapping)
        print(f"   - Inserted {len(mappings)} key mappings")

        # 3. Create main quarterly ROIC data table (simplified structure)
        print("\n3. Creating quarterly_roic_data table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS excel.quarterly_roic_data (
                id SERIAL PRIMARY KEY,
                securities_code VARCHAR(10) NOT NULL,
                company_name_jp VARCHAR(500),

                -- Sample of financial columns (simplified for testing)
                cash_deposits_0q NUMERIC,
                sales_0q NUMERIC,
                roic_0q NUMERIC,
                total_assets_0q NUMERIC,
                net_assets_0q NUMERIC,

                -- Store all other columns as JSONB for flexibility
                additional_metrics JSONB,

                -- Metadata
                data_date DATE NOT NULL,
                import_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                CONSTRAINT unique_quarterly_company_date UNIQUE (securities_code, data_date)
            )
        """)
        print("   - Main data table created")

        # 4. Create indexes
        print("\n4. Creating indexes...")
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_qrd_securities_code ON excel.quarterly_roic_data(securities_code)",
            "CREATE INDEX IF NOT EXISTS idx_qrd_data_date ON excel.quarterly_roic_data(data_date)",
            "CREATE INDEX IF NOT EXISTS idx_qrd_company_name ON excel.quarterly_roic_data(company_name_jp)"
        ]

        for idx in indexes:
            cursor.execute(idx)
        print(f"   - Created {len(indexes)} indexes")

        # 5. Create history table
        print("\n5. Creating quarterly_roic_history table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS excel.quarterly_roic_history (
                history_id SERIAL PRIMARY KEY,
                snapshot_date DATE NOT NULL,
                securities_code VARCHAR(10) NOT NULL,
                company_name_jp VARCHAR(500),

                -- Sample columns
                cash_deposits_0q NUMERIC,
                sales_0q NUMERIC,
                roic_0q NUMERIC,
                total_assets_0q NUMERIC,
                net_assets_0q NUMERIC,

                -- Store all other columns as JSONB
                additional_metrics JSONB,

                import_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                CONSTRAINT unique_qrh_company_date UNIQUE (securities_code, snapshot_date)
            )
        """)
        print("   - History table created")

        # 6. Create view for Japanese querying
        print("\n6. Creating Japanese view...")
        cursor.execute("""
            CREATE OR REPLACE VIEW excel.v_quarterly_roic_japanese AS
            SELECT
                securities_code as "code",
                company_name_jp as "日本語名称",
                cash_deposits_0q as "0期前現預金",
                sales_0q as "売上高-0",
                roic_0q as "ROIC-0",
                total_assets_0q as "0期前総資産",
                net_assets_0q as "0期前純資産",
                data_date as "データ日付"
            FROM excel.quarterly_roic_data
        """)
        print("   - Japanese view created")

        # 7. Add comments
        print("\n7. Adding table comments...")
        cursor.execute("COMMENT ON TABLE excel.quarterly_roic_data IS 'Quarterly ROIC data from GCC9BOX.xlsm'")
        cursor.execute("COMMENT ON TABLE excel.quarterly_roic_history IS 'Historical snapshots of quarterly ROIC data'")
        cursor.execute("COMMENT ON TABLE excel.column_mapping IS 'Japanese-English column name mappings'")
        print("   - Comments added")

        # Commit all changes
        conn.commit()

        # Verify tables were created
        print("\n" + "="*60)
        print("Verification:")
        print("="*60)

        cursor.execute("""
            SELECT table_name, table_type
            FROM information_schema.tables
            WHERE table_schema = 'excel'
            ORDER BY table_name
        """)
        tables = cursor.fetchall()

        print(f"\nTables/Views in excel schema:")
        for table_name, table_type in tables:
            if table_type == 'BASE TABLE':
                cursor.execute(f"SELECT COUNT(*) FROM excel.{table_name}")
                count = cursor.fetchone()[0]
                print(f"  - excel.{table_name} ({table_type}): {count} records")
            else:
                print(f"  - excel.{table_name} ({table_type})")

        cursor.close()
        conn.close()

        print("\n✅ All tables created successfully!")
        print("\nNote: This is a simplified version with key columns.")
        print("The full 245-column structure can be added by importing data")
        print("which will populate the 'additional_metrics' JSONB column.")

        return True

    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = create_tables()
    sys.exit(0 if success else 1)