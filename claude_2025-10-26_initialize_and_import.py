#!/usr/bin/env python3
"""
EDINET Database Initialization and Data Import
Complete process: Initialize schema -> Unzip files -> Import data
Created: 2025-10-26
"""

import os
import sys
import io
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from pathlib import Path
from dotenv import load_dotenv
import subprocess

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Load environment
load_dotenv()

# Database config
DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'localhost'),
    "port": os.getenv('POSTGRES_PORT', '5432'),
    "database": os.getenv('POSTGRES_DB', 'edinet'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD', 'SecurePassword123!')
}

BASE_DIR = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking")
SCHEMA_FILE = BASE_DIR / "postgreSQL" / "sql" / "01_init_schema.sql"

def check_database_exists():
    """Check if edinet database exists"""
    try:
        # Connect to default postgres database
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'edinet'")
        exists = cursor.fetchone() is not None

        cursor.close()
        conn.close()

        return exists
    except Exception as e:
        print(f"[ERROR] Failed to check database: {e}")
        return False

def create_database():
    """Create edinet database"""
    try:
        print("\n[STEP 1] Creating edinet database...")

        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        cursor.execute("CREATE DATABASE edinet")
        print("[SUCCESS] Database 'edinet' created")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"[ERROR] Failed to create database: {e}")
        raise

def initialize_schema():
    """Initialize database schema"""
    try:
        print("\n[STEP 2] Initializing database schema...")

        # Read schema file
        with open(SCHEMA_FILE, 'r', encoding='utf-8') as f:
            schema_sql = f.read()

        # Connect to edinet database
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = True
        cursor = conn.cursor()

        # Execute schema SQL
        cursor.execute(schema_sql)
        print("[SUCCESS] Schema initialized")

        # Verify tables created
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'edinet'
            ORDER BY table_name
        """)

        tables = cursor.fetchall()
        print(f"\nTables created: {len(tables)}")
        for table in tables:
            print(f"  - {table[0]}")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"[ERROR] Failed to initialize schema: {e}")
        raise

def run_securities_processor():
    """Run the securities report processor"""
    try:
        print("\n[STEP 3] Running securities report processor...")
        print("This will unzip files and import data into database...")

        processor_script = BASE_DIR / "EDINET" / "importers" / "claude_2025-10-26_securities_report_processor.py"

        # Run the processor
        result = subprocess.run(
            [sys.executable, str(processor_script)],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
            encoding='utf-8'
        )

        print(result.stdout)
        if result.stderr:
            print(result.stderr)

        if result.returncode == 0:
            print("\n[SUCCESS] Securities report processor completed")
        else:
            print(f"\n[ERROR] Processor failed with return code: {result.returncode}")

    except Exception as e:
        print(f"[ERROR] Failed to run processor: {e}")
        raise

def main():
    """Main execution"""
    print("=" * 60)
    print("EDINET Database Initialization and Import Process")
    print("=" * 60)

    # Check if database exists
    if not check_database_exists():
        print("\n[INFO] Database does not exist. Creating...")
        create_database()
    else:
        print("\n[INFO] Database 'edinet' already exists")

    # Initialize schema
    initialize_schema()

    # Run processor
    run_securities_processor()

    print("\n" + "=" * 60)
    print("[COMPLETE] All processes finished")
    print("=" * 60)

if __name__ == "__main__":
    main()
