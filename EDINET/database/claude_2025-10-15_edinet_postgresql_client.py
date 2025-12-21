#!/usr/bin/env python3
"""
EDINET PostgreSQL Database Client
Automatic connection and query tool for EDINET financial database

This script provides automatic access to the EDINET PostgreSQL database
from any working directory, with built-in connection management and
common query functions.

Author: Claude
Date: 2025-10-15
Location: G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking
"""

import os
import sys
import subprocess
import psycopg2
from psycopg2 import sql, pool
from psycopg2.extras import RealDictCursor
import pandas as pd
from pathlib import Path
from contextlib import contextmanager
import logging
from typing import Optional, Dict, List, Any
import json
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database configuration
EDINET_BASE_PATH = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet")
POSTGRESQL_PATH = EDINET_BASE_PATH / "postgreSQL"

# Database connection parameters
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'edinet',
    'user': 'postgres',
    'password': 'SecurePassword123!'
}

# Docker configuration
DOCKER_COMPOSE_FILE = "claude_2025-01-13_docker-compose.yml"
CONTAINER_NAME = "edinet_postgres"


class EDINETDatabaseClient:
    """Client for interacting with EDINET PostgreSQL database"""

    def __init__(self, auto_start: bool = True):
        """
        Initialize EDINET database client

        Args:
            auto_start: Automatically start Docker container if not running
        """
        self.config = DB_CONFIG
        self.connection_pool = None
        self.auto_start = auto_start

        if self.auto_start:
            self.ensure_database_running()

        self.initialize_connection_pool()

    def ensure_database_running(self) -> bool:
        """Ensure PostgreSQL Docker container is running"""
        try:
            # Check if Docker is running
            result = subprocess.run(
                ["docker", "ps"],
                capture_output=True,
                text=True,
                shell=True
            )

            if result.returncode != 0:
                logger.error("Docker is not running. Please start Docker Desktop.")
                return False

            # Check if container is running
            result = subprocess.run(
                ["docker", "ps", "--filter", f"name={CONTAINER_NAME}", "--format", "{{.Names}}"],
                capture_output=True,
                text=True,
                shell=True
            )

            if CONTAINER_NAME in result.stdout:
                logger.info(f"Container {CONTAINER_NAME} is already running")
                return True

            # Start container
            logger.info(f"Starting {CONTAINER_NAME} container...")
            os.chdir(POSTGRESQL_PATH)
            result = subprocess.run(
                ["docker-compose", "-f", DOCKER_COMPOSE_FILE, "up", "-d"],
                capture_output=True,
                text=True,
                shell=True
            )

            if result.returncode == 0:
                logger.info("Container started successfully")
                return True
            else:
                logger.error(f"Failed to start container: {result.stderr}")
                return False

        except Exception as e:
            logger.error(f"Error checking/starting database: {e}")
            return False

    def initialize_connection_pool(self, min_conn: int = 1, max_conn: int = 10):
        """Initialize connection pool for efficient database access"""
        try:
            self.connection_pool = pool.SimpleConnectionPool(
                min_conn,
                max_conn,
                **self.config
            )
            logger.info("Connection pool initialized successfully")
        except psycopg2.Error as e:
            logger.error(f"Failed to initialize connection pool: {e}")
            raise

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = None
        try:
            conn = self.connection_pool.getconn()
            yield conn
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            if conn:
                self.connection_pool.putconn(conn)

    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict]:
        """
        Execute a SELECT query and return results as list of dictionaries

        Args:
            query: SQL query string
            params: Query parameters

        Returns:
            List of dictionaries containing query results
        """
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                return cursor.fetchall()

    def execute_dataframe_query(self, query: str, params: Optional[tuple] = None) -> pd.DataFrame:
        """
        Execute query and return results as pandas DataFrame

        Args:
            query: SQL query string
            params: Query parameters

        Returns:
            pandas DataFrame with query results
        """
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=params)

    def get_companies(self, limit: Optional[int] = None) -> pd.DataFrame:
        """Get list of companies from database"""
        query = """
            SELECT edinet_code, company_name, securities_code
            FROM companies
            ORDER BY company_name
        """
        if limit:
            query += f" LIMIT {limit}"

        return self.execute_dataframe_query(query)

    def get_company_financials(
        self,
        edinet_code: str,
        fiscal_year: Optional[str] = None,
        item_names: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        Get financial data for a specific company

        Args:
            edinet_code: EDINET code of the company
            fiscal_year: Fiscal year end date (YYYY-MM-DD format)
            item_names: List of specific item names to retrieve

        Returns:
            DataFrame with financial data
        """
        query = """
            SELECT
                c.company_name,
                d.fiscal_year_end,
                d.submission_date,
                fd.item_name,
                fd.value,
                fd.value_numeric,
                fd.unit,
                fd.consolidation_type,
                fd.period_type
            FROM financial_data fd
            JOIN documents d ON fd.document_id = d.document_id
            JOIN companies c ON d.edinet_code = c.edinet_code
            WHERE c.edinet_code = %s
        """

        params = [edinet_code]

        if fiscal_year:
            query += " AND d.fiscal_year_end = %s"
            params.append(fiscal_year)

        if item_names:
            placeholders = ','.join(['%s'] * len(item_names))
            query += f" AND fd.item_name IN ({placeholders})"
            params.extend(item_names)

        query += " ORDER BY d.fiscal_year_end DESC, fd.item_name"

        return self.execute_dataframe_query(query, tuple(params))

    def search_companies(self, search_term: str) -> pd.DataFrame:
        """Search companies by name or securities code"""
        query = """
            SELECT edinet_code, company_name, securities_code
            FROM companies
            WHERE company_name ILIKE %s
               OR securities_code ILIKE %s
            ORDER BY company_name
        """
        search_pattern = f"%{search_term}%"
        return self.execute_dataframe_query(query, (search_pattern, search_pattern))

    def get_latest_documents(self, limit: int = 10) -> pd.DataFrame:
        """Get latest submitted documents"""
        query = """
            SELECT
                c.company_name,
                d.document_type,
                d.fiscal_year_end,
                d.submission_date,
                d.file_name,
                d.record_count
            FROM documents d
            JOIN companies c ON d.edinet_code = c.edinet_code
            ORDER BY d.submission_date DESC
            LIMIT %s
        """
        return self.execute_dataframe_query(query, (limit,))

    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        stats = {}

        # Table sizes
        size_query = """
            SELECT
                schemaname,
                tablename,
                pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
            FROM pg_tables
            WHERE schemaname = 'public'
            ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
        """
        stats['table_sizes'] = self.execute_query(size_query)

        # Record counts
        count_queries = {
            'companies': "SELECT COUNT(*) as count FROM companies",
            'documents': "SELECT COUNT(*) as count FROM documents",
            'financial_data': "SELECT COUNT(*) as count FROM financial_data"
        }

        for table, query in count_queries.items():
            result = self.execute_query(query)
            stats[f'{table}_count'] = result[0]['count'] if result else 0

        return stats

    def export_to_excel(self, df: pd.DataFrame, filename: str):
        """Export DataFrame to Excel file"""
        output_path = Path(filename)
        df.to_excel(output_path, index=False, engine='openpyxl')
        logger.info(f"Data exported to {output_path}")

    def close(self):
        """Close all database connections"""
        if self.connection_pool:
            self.connection_pool.closeall()
            logger.info("All connections closed")


def main():
    """Main function with example usage"""
    print("=" * 60)
    print("EDINET PostgreSQL Database Client")
    print("=" * 60)

    # Initialize client
    client = EDINETDatabaseClient(auto_start=True)

    try:
        # Get database statistics
        print("\n[Database Statistics]")
        stats = client.get_database_stats()
        print(f"Companies: {stats['companies_count']:,}")
        print(f"Documents: {stats['documents_count']:,}")
        print(f"Financial Records: {stats['financial_data_count']:,}")

        # List companies
        print("\n[Sample Companies]")
        companies = client.get_companies(limit=5)
        if not companies.empty:
            print(companies.to_string(index=False))
        else:
            print("No companies found in database")

        # Search for Nittoc
        print("\n[Searching for Nittoc Construction]")
        nittoc = client.search_companies("日特建設")
        if not nittoc.empty:
            print(nittoc.to_string(index=False))

            # Get financial data
            edinet_code = nittoc.iloc[0]['edinet_code']
            print(f"\n[Financial Data for {edinet_code}]")
            financials = client.get_company_financials(
                edinet_code,
                item_names=['売上高', '営業利益', '当期純利益']
            )
            if not financials.empty:
                print(financials.head(10).to_string(index=False))

        # Latest documents
        print("\n[Latest Documents]")
        docs = client.get_latest_documents(5)
        if not docs.empty:
            print(docs.to_string(index=False))

    except Exception as e:
        logger.error(f"Error in main: {e}")

    finally:
        client.close()
        print("\n" + "=" * 60)
        print("Client closed successfully")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='EDINET PostgreSQL Database Client')
    parser.add_argument('--company', help='Search for specific company')
    parser.add_argument('--edinet', help='Get data for specific EDINET code')
    parser.add_argument('--export', help='Export results to Excel file')
    parser.add_argument('--stats', action='store_true', help='Show database statistics')

    args = parser.parse_args()

    if args.stats:
        client = EDINETDatabaseClient()
        stats = client.get_database_stats()
        print(json.dumps(stats, indent=2, default=str))
        client.close()

    elif args.company:
        client = EDINETDatabaseClient()
        results = client.search_companies(args.company)
        print(results.to_string(index=False))
        if args.export:
            client.export_to_excel(results, args.export)
        client.close()

    elif args.edinet:
        client = EDINETDatabaseClient()
        results = client.get_company_financials(args.edinet)
        print(results.to_string(index=False))
        if args.export:
            client.export_to_excel(results, args.export)
        client.close()

    else:
        main()