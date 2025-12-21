#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Manage Database Views
データベースビューの管理

Analyze and clean up database views:
- List all views
- Check usage and dependencies
- Delete unnecessary views

Created: 2025-10-26
"""

import psycopg2
import sys
import io
from datetime import datetime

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

def analyze_views(cursor):
    """Analyze all existing views"""

    print("=" * 80)
    print("DATABASE VIEW ANALYSIS")
    print("=" * 80)

    # Get all views
    cursor.execute("""
        SELECT
            schemaname,
            viewname,
            viewowner
        FROM pg_views
        WHERE schemaname = 'public'
        ORDER BY viewname;
    """)

    views = cursor.fetchall()
    print(f"\n📊 Found {len(views)} views in database:\n")

    view_details = []

    for schema, viewname, owner in views:
        # Get view definition
        cursor.execute("""
            SELECT definition
            FROM pg_views
            WHERE schemaname = %s
            AND viewname = %s
        """, (schema, viewname))

        definition = cursor.fetchone()[0]

        # Try to get row count (may fail for complex views)
        row_count = "N/A"
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {viewname}")
            row_count = cursor.fetchone()[0]
        except:
            row_count = "Error"

        # Check if view references tables that exist
        references_valid = True
        references_old_table = False

        if 'edinet_master_history_old' in definition:
            references_old_table = True

        # Check for import_log references (old table that doesn't exist)
        if 'import_log' in definition and 'import_history' not in definition:
            references_valid = False

        view_details.append({
            'name': viewname,
            'row_count': row_count,
            'references_valid': references_valid,
            'references_old': references_old_table,
            'definition': definition[:200],  # First 200 chars
            'full_definition': definition
        })

    # Categorize views
    print("📋 VIEW CATEGORIES:\n")

    # 1. Compatibility views (created for migration)
    print("1️⃣ COMPATIBILITY VIEWS (for backward compatibility):")
    print("-" * 60)
    compatibility_views = ['edinet_master_history', 'edinet_master_history_view', 'import_log']
    for view in view_details:
        if view['name'] in compatibility_views:
            status = "✓" if view['references_valid'] else "✗"
            print(f"  {status} {view['name']:35} | Rows: {view['row_count']}")

    # 2. Nittoc-specific views
    print("\n2️⃣ NITTOC-SPECIFIC VIEWS (company-specific):")
    print("-" * 60)
    nittoc_views = [v for v in view_details if 'nittoc' in v['name'].lower()]
    for view in nittoc_views:
        status = "✓" if view['references_valid'] else "✗"
        print(f"  {status} {view['name']:35} | Rows: {view['row_count']}")

    # 3. Financial analysis views
    print("\n3️⃣ FINANCIAL ANALYSIS VIEWS:")
    print("-" * 60)
    financial_views = ['v_financial_data_summary', 'v_financial_elements_categorized',
                      'v_financial_elements_master', 'v_current_listed_companies']
    for view in view_details:
        if view['name'] in financial_views:
            status = "✓" if view['references_valid'] else "✗"
            print(f"  {status} {view['name']:35} | Rows: {view['row_count']}")

    # 4. Views with issues
    print("\n⚠️ VIEWS WITH POTENTIAL ISSUES:")
    print("-" * 60)
    for view in view_details:
        if not view['references_valid'] or view['row_count'] == "Error":
            print(f"  ✗ {view['name']:35} | Issue: ", end="")
            if not view['references_valid']:
                print("References missing tables")
            elif view['row_count'] == "Error":
                print("Cannot query (broken references)")

    return view_details

def recommend_deletions(view_details):
    """Recommend which views to delete"""

    print("\n" + "=" * 80)
    print("RECOMMENDATIONS")
    print("=" * 80)

    delete_recommendations = []
    keep_recommendations = []

    for view in view_details:
        name = view['name']

        # Recommend deletion criteria
        should_delete = False
        reason = ""

        # 1. Nittoc-specific views (not needed for general use)
        if 'nittoc' in name.lower():
            should_delete = True
            reason = "Company-specific view (Nittoc)"

        # 2. Broken views
        elif not view['references_valid']:
            should_delete = True
            reason = "References missing tables"

        # 3. Error views
        elif view['row_count'] == "Error":
            should_delete = True
            reason = "Cannot query (broken)"

        # 4. Redundant compatibility views
        elif name == 'edinet_master_history_view':  # Duplicate of edinet_master_history
            should_delete = True
            reason = "Redundant (duplicate of edinet_master_history)"

        # 5. Old import_log view (if exists)
        elif name == 'import_log' and 'import_log' not in view['full_definition']:
            should_delete = True
            reason = "Old compatibility view (use import_history instead)"

        if should_delete:
            delete_recommendations.append((name, reason))
        else:
            keep_recommendations.append((name, "Useful for analysis"))

    print("\n🗑️ RECOMMENDED FOR DELETION:")
    print("-" * 60)
    for name, reason in delete_recommendations:
        print(f"  • {name:35} | Reason: {reason}")

    print("\n✅ RECOMMENDED TO KEEP:")
    print("-" * 60)
    for name, reason in keep_recommendations:
        print(f"  • {name:35} | {reason}")

    return delete_recommendations, keep_recommendations

def delete_views(cursor, views_to_delete, auto_confirm=False):
    """Delete specified views"""

    if not views_to_delete:
        print("\n✅ No views to delete")
        return

    print("\n" + "=" * 80)
    print("DELETE VIEWS")
    print("=" * 80)

    print(f"\n⚠️  About to delete {len(views_to_delete)} views:")
    for name, reason in views_to_delete:
        print(f"  • {name} ({reason})")

    if not auto_confirm:
        response = input("\nProceed with deletion? (yes/no): ")
        if response.lower() != 'yes':
            print("❌ Deletion cancelled")
            return

    deleted = []
    failed = []

    for name, reason in views_to_delete:
        try:
            cursor.execute(f"DROP VIEW IF EXISTS {name} CASCADE")
            deleted.append(name)
            print(f"  ✓ Deleted: {name}")
        except Exception as e:
            failed.append((name, str(e)))
            print(f"  ✗ Failed to delete {name}: {e}")

    return deleted, failed

def create_useful_views(cursor):
    """Create or replace useful analysis views"""

    print("\n" + "=" * 80)
    print("CREATE/UPDATE USEFUL VIEWS")
    print("=" * 80)

    views_to_create = [
        {
            'name': 'v_company_import_summary',
            'description': 'Summary of imports per company',
            'sql': """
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
            """
        },
        {
            'name': 'v_textblock_content',
            'description': 'TextBlock content overview',
            'sql': """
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
            """
        }
    ]

    for view_def in views_to_create:
        try:
            cursor.execute(view_def['sql'])
            print(f"  ✓ Created/Updated: {view_def['name']}")
            print(f"    Purpose: {view_def['description']}")
        except Exception as e:
            print(f"  ✗ Failed to create {view_def['name']}: {e}")

def main():
    """Main execution"""

    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        print("✓ Connected to database\n")

        # Analyze existing views
        view_details = analyze_views(cursor)

        # Get recommendations
        delete_recs, keep_recs = recommend_deletions(view_details)

        # Auto-delete broken and unnecessary views
        if delete_recs:
            # For safety, ask for confirmation
            print("\n" + "="*80)
            print("CONFIRMATION REQUIRED")
            print("="*80)
            deleted, failed = delete_views(cursor, delete_recs, auto_confirm=False)

            if deleted:
                conn.commit()
                print(f"\n✅ Successfully deleted {len(deleted)} views")

        # Create useful views
        create_useful_views(cursor)
        conn.commit()

        # Final summary
        print("\n" + "=" * 80)
        print("FINAL DATABASE VIEW STATUS")
        print("=" * 80)

        cursor.execute("""
            SELECT COUNT(*) FROM pg_views WHERE schemaname = 'public'
        """)
        final_count = cursor.fetchone()[0]

        print(f"\n✅ Database now has {final_count} views")
        print("\nViews are organized and optimized for:")
        print("  • Company analysis (v_company_import_summary)")
        print("  • TextBlock content analysis (v_textblock_content)")
        print("  • Financial data analysis (v_financial_*)")
        print("  • Backward compatibility (edinet_master_history)")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()