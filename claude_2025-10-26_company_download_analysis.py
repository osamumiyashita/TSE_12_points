#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Comprehensive analysis of downloaded companies in EDINET database
"""

import psycopg2
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

def main():
    # Database connection parameters
    conn_params = {
        'host': os.getenv('POSTGRES_HOST', 'localhost'),
        'port': os.getenv('POSTGRES_PORT', 5432),
        'database': os.getenv('POSTGRES_DB', 'edinet'),
        'user': os.getenv('POSTGRES_USER', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD', 'password')
    }

    try:
        # Connect to the database
        conn = psycopg2.connect(**conn_params)
        cursor = conn.cursor()

        print("=" * 80)
        print(" EDINET DATABASE - COMPANY DOWNLOAD STATISTICS")
        print("=" * 80)
        print(f" Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)

        # 1. Overall statistics from import_history
        cursor.execute("""
            SELECT COUNT(DISTINCT edinet_code) as unique_companies,
                   COUNT(*) as total_imports,
                   COUNT(DISTINCT doc_id) as unique_documents,
                   COUNT(DISTINCT CASE WHEN status = 'completed' THEN edinet_code END) as completed_companies,
                   COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_imports
            FROM public.import_history
        """)
        stats = cursor.fetchone()

        print("\n1. IMPORT HISTORY STATISTICS")
        print("-" * 40)
        print(f"   Total unique companies: {stats[0]:,}")
        print(f"   Successfully imported companies: {stats[3]:,}")
        print(f"   Total import records: {stats[1]:,}")
        print(f"   Successful imports: {stats[4]:,}")
        print(f"   Unique documents: {stats[2]:,}")

        # 2. Financial data statistics
        cursor.execute("""
            SELECT COUNT(DISTINCT edinet_code) as companies,
                   COUNT(*) as total_records,
                   MIN(fiscal_year) as earliest_year,
                   MAX(fiscal_year) as latest_year
            FROM edinet.financial_data
        """)
        fin_stats = cursor.fetchone()

        if fin_stats[0]:
            print("\n2. FINANCIAL DATA COVERAGE")
            print("-" * 40)
            print(f"   Companies with financial data: {fin_stats[0]:,}")
            print(f"   Total financial records: {fin_stats[1]:,}")
            print(f"   Fiscal year range: {fin_stats[2]} - {fin_stats[3]}")

        # 3. Target companies vs actual downloads
        cursor.execute("""
            SELECT COUNT(*) FROM edinet.target_companies
        """)
        target_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(DISTINCT tc.edinet_code)
            FROM edinet.target_companies tc
            INNER JOIN public.import_history ih ON tc.edinet_code = ih.edinet_code
            WHERE ih.status = 'completed'
        """)
        downloaded_targets = cursor.fetchone()[0]

        print("\n3. TARGET COMPANIES ANALYSIS")
        print("-" * 40)
        print(f"   Total target companies: {target_count:,}")
        print(f"   Downloaded target companies: {downloaded_targets:,}")
        print(f"   Download completion rate: {(downloaded_targets/target_count*100):.1f}%")

        # 4. Master data statistics
        cursor.execute("""
            SELECT COUNT(*) as total,
                   COUNT(DISTINCT edinet_code) as unique_codes,
                   COUNT(DISTINCT CASE WHEN listing_status = '上場' THEN edinet_code END) as listed
            FROM public.edinet_master
        """)
        master_stats = cursor.fetchone()

        print("\n4. EDINET MASTER DATA")
        print("-" * 40)
        print(f"   Total master records: {master_stats[0]:,}")
        print(f"   Unique EDINET codes: {master_stats[1]:,}")
        print(f"   Listed companies: {master_stats[2]:,}")

        # 5. Top 10 companies by import count
        cursor.execute("""
            SELECT company_name, edinet_code, COUNT(*) as import_count
            FROM public.import_history
            WHERE status = 'completed'
            GROUP BY company_name, edinet_code
            ORDER BY import_count DESC
            LIMIT 10
        """)
        top_companies = cursor.fetchall()

        if top_companies:
            print("\n5. TOP 10 COMPANIES BY IMPORT COUNT")
            print("-" * 40)
            for i, (name, code, count) in enumerate(top_companies, 1):
                print(f"   {i:2}. {name:<40} ({code}): {count} imports")

        # 6. Import status breakdown
        cursor.execute("""
            SELECT status,
                   COUNT(DISTINCT edinet_code) as companies,
                   COUNT(*) as imports
            FROM public.import_history
            GROUP BY status
            ORDER BY imports DESC
        """)
        status_breakdown = cursor.fetchall()

        print("\n6. IMPORT STATUS BREAKDOWN")
        print("-" * 40)
        for status, companies, imports in status_breakdown:
            print(f"   {status:<15}: {companies:>5} companies, {imports:>6} imports")

        # 7. Data quality check
        cursor.execute("""
            SELECT
                (SELECT COUNT(DISTINCT edinet_code) FROM public.import_history) as imported,
                (SELECT COUNT(DISTINCT edinet_code) FROM edinet.financial_data) as with_financials,
                (SELECT COUNT(*) FROM public.edinet_master) as in_master
        """)
        quality = cursor.fetchone()

        print("\n7. DATA QUALITY SUMMARY")
        print("-" * 40)
        print(f"   Companies imported: {quality[0]:,}")
        print(f"   Companies with financial data: {quality[1]:,}")
        print(f"   Companies in master list: {quality[2]:,}")

        cursor.close()
        conn.close()

        print("\n" + "=" * 80)
        print(" ANALYSIS COMPLETE")
        print("=" * 80)

    except Exception as e:
        print(f"\n[ERROR] Database error: {e}")

if __name__ == "__main__":
    main()