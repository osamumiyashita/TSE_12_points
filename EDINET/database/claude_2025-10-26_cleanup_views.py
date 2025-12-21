#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cleanup Database Views
データベースビューのクリーンアップ

Delete unnecessary views and create useful ones

Created: 2025-10-26
"""

import psycopg2
import sys
import io

# Set encoding for Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

def cleanup_views():
    """Cleanup unnecessary views"""

    print("=" * 80)
    print("DATABASE VIEW CLEANUP")
    print("=" * 80)

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("✓ Connected to database\n")

        # List of views to delete
        views_to_delete = [
            'edinet_master_history_view',  # Redundant
            'v_nittoc_esg_all',            # Company-specific
            'v_nittoc_esg_environmental',  # Company-specific
            'v_nittoc_esg_governance',     # Company-specific
            'v_nittoc_esg_social',         # Company-specific
            'v_nittoc_hr_metrics',         # Company-specific
            'v_nittoc_hr_summary'          # Company-specific
        ]

        print("🗑️ DELETING UNNECESSARY VIEWS:")
        print("-" * 60)

        deleted = []
        failed = []

        for view in views_to_delete:
            try:
                cursor.execute(f"DROP VIEW IF EXISTS {view} CASCADE")
                deleted.append(view)
                print(f"  ✓ Deleted: {view}")
            except Exception as e:
                failed.append(view)
                print(f"  ✗ Failed: {view} - {e}")

        # Create new useful views
        print("\n✨ CREATING USEFUL VIEWS:")
        print("-" * 60)

        # 1. Company Import Summary
        cursor.execute("""
            CREATE OR REPLACE VIEW v_company_import_summary AS
            SELECT
                em.edinet_code,
                em.securities_code,
                em.company_name_jp,
                em.industry_type,
                COUNT(DISTINCT ih.id) as total_imports,
                COUNT(DISTINCT CASE WHEN ih.status = 'success' THEN ih.id END) as successful_imports,
                COUNT(DISTINCT fr.fiscal_year_end) as fiscal_years_available,
                COUNT(fr.id) as total_financial_records,
                MAX(ih.import_date) as last_import_date
            FROM edinet_master em
            LEFT JOIN import_history ih ON em.edinet_code = ih.edinet_code
            LEFT JOIN financial_reports fr ON em.edinet_code = fr.edinet_code
            GROUP BY em.edinet_code, em.securities_code, em.company_name_jp, em.industry_type
        """)
        print("  ✓ Created: v_company_import_summary")

        # 2. TextBlock Content View
        cursor.execute("""
            CREATE OR REPLACE VIEW v_textblock_content AS
            SELECT
                em.edinet_code,
                em.securities_code,
                em.company_name_jp,
                fr.element_id,
                fr.element_name_jp,
                fr.fiscal_year_end,
                LENGTH(fr.value) as content_length,
                LEFT(fr.value, 200) as content_preview
            FROM financial_reports fr
            JOIN edinet_master em ON fr.edinet_code = em.edinet_code
            WHERE fr.element_id LIKE '%TextBlock%'
        """)
        print("  ✓ Created: v_textblock_content")

        # 3. Recent Imports View
        cursor.execute("""
            CREATE OR REPLACE VIEW v_recent_imports AS
            SELECT
                ih.file_name,
                em.edinet_code,
                em.securities_code,
                em.company_name_jp,
                ih.fiscal_year_end,
                ih.records_imported,
                ih.status,
                ih.import_date
            FROM import_history ih
            JOIN edinet_master em ON ih.edinet_code = em.edinet_code
            WHERE ih.import_date > CURRENT_DATE - INTERVAL '30 days'
            ORDER BY ih.import_date DESC
        """)
        print("  ✓ Created: v_recent_imports")

        # Commit changes
        conn.commit()

        # Show final status
        print("\n" + "=" * 80)
        print("CLEANUP COMPLETE")
        print("=" * 80)

        # Count remaining views
        cursor.execute("""
            SELECT COUNT(*) FROM pg_views WHERE schemaname = 'public'
        """)
        view_count = cursor.fetchone()[0]

        # List remaining views
        cursor.execute("""
            SELECT viewname FROM pg_views
            WHERE schemaname = 'public'
            ORDER BY viewname
        """)
        remaining_views = cursor.fetchall()

        print(f"\n✅ Deleted {len(deleted)} unnecessary views")
        if failed:
            print(f"⚠️  Failed to delete {len(failed)} views")

        print(f"\n📊 Database now has {view_count} views:")
        print("-" * 60)
        for view in remaining_views:
            # Get row count for each view
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {view[0]}")
                count = cursor.fetchone()[0]
                print(f"  • {view[0]:40} ({count:,} rows)")
            except:
                print(f"  • {view[0]:40} (N/A)")

        print("\n✨ Views are now organized for:")
        print("  • General financial analysis")
        print("  • Company import tracking")
        print("  • TextBlock content analysis")
        print("  • Recent activity monitoring")
        print("\n❌ Removed:")
        print("  • Nittoc-specific views (company-specific)")
        print("  • Redundant compatibility views")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    cleanup_views()