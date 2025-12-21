#!/usr/bin/env python3
"""
Query EDINET database for company 2164 takeover defense measures (買収防衛策)

This script queries the EDINET database for all information related to
takeover defense measures for securities code 2164.

Author: Claude
Date: 2025-11-01
"""

import sys
from pathlib import Path
import pandas as pd
import json

# Add EDINET database path to system path
edinet_database_path = Path(__file__).parent / 'EDINET' / 'database'
sys.path.insert(0, str(edinet_database_path))

# Import with the correct module name (underscores instead of hyphens)
import importlib.util
client_path = edinet_database_path / 'claude_2025-10-15_edinet_postgresql_client.py'
spec = importlib.util.spec_from_file_location("edinet_client", client_path)
edinet_client = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edinet_client)
EDINETDatabaseClient = edinet_client.EDINETDatabaseClient

def query_company_2164_takeover_defense():
    """Query database for company 2164 takeover defense information"""

    client = EDINETDatabaseClient(auto_start=True)

    try:
        print("=" * 80)
        print("Querying EDINET Database for Company 2164 - Takeover Defense Measures")
        print("=" * 80)

        # Step 1: Find company information for securities code 2164
        print("\n[Step 1] Finding company information for securities code 2164...")
        company_query = """
            SELECT edinet_code, company_name, securities_code
            FROM companies
            WHERE securities_code = '2164'
        """

        companies = client.execute_dataframe_query(company_query)

        if companies.empty:
            print("No company found with securities code 2164")
            return None

        print(f"\nFound company:")
        print(companies.to_string(index=False))

        edinet_code = companies.iloc[0]['edinet_code']
        company_name = companies.iloc[0]['company_name']

        # Step 2: Search for takeover defense related data
        print(f"\n[Step 2] Searching for takeover defense measures (買収防衛策)...")

        # Query 1: Search in item names containing 買収防衛
        defense_query = """
            SELECT DISTINCT
                c.company_name,
                c.securities_code,
                d.fiscal_year_end,
                d.submission_date,
                d.document_type,
                fd.item_name,
                fd.value,
                fd.consolidation_type,
                fd.period_type
            FROM financial_data fd
            JOIN documents d ON fd.document_id = d.document_id
            JOIN companies c ON d.edinet_code = c.edinet_code
            WHERE c.securities_code = '2164'
            AND (
                fd.item_name ILIKE '%買収防衛%'
                OR fd.item_name ILIKE '%takeover defense%'
                OR fd.item_name ILIKE '%買収%'
                OR fd.item_name ILIKE '%防衛策%'
                OR fd.value ILIKE '%買収防衛%'
                OR fd.value ILIKE '%takeover defense%'
            )
            ORDER BY d.submission_date DESC, fd.item_name
        """

        defense_data = client.execute_dataframe_query(defense_query)

        print(f"\nFound {len(defense_data)} records related to takeover defense")

        if not defense_data.empty:
            print("\n[Takeover Defense Data]")
            print(defense_data.to_string(index=False))

            # Save to CSV
            output_csv = Path(__file__).parent / f"claude_2025-11-01_2164_takeover_defense_data.csv"
            defense_data.to_csv(output_csv, index=False, encoding='utf-8-sig')
            print(f"\nData saved to: {output_csv}")

        # Step 3: Search in all text blocks for broader context
        print(f"\n[Step 3] Searching all documents for related information...")

        text_query = """
            SELECT
                d.fiscal_year_end,
                d.submission_date,
                d.document_type,
                d.file_name,
                COUNT(*) as mention_count
            FROM documents d
            WHERE d.edinet_code = %s
            GROUP BY d.fiscal_year_end, d.submission_date, d.document_type, d.file_name
            ORDER BY d.submission_date DESC
        """

        documents = client.execute_dataframe_query(text_query, (edinet_code,))

        print(f"\nFound {len(documents)} documents for company {company_name}")
        print("\n[Available Documents]")
        print(documents.head(20).to_string(index=False))

        # Step 4: Get all available item names for this company
        print(f"\n[Step 4] Getting all available data items for analysis...")

        items_query = """
            SELECT DISTINCT
                fd.item_name,
                COUNT(*) as count
            FROM financial_data fd
            JOIN documents d ON fd.document_id = d.document_id
            WHERE d.edinet_code = %s
            GROUP BY fd.item_name
            ORDER BY fd.item_name
        """

        items = client.execute_dataframe_query(items_query, (edinet_code,))

        print(f"\nFound {len(items)} unique data items")

        # Filter items that might contain relevant information
        relevant_keywords = ['買収', '防衛', '株式', '議決権', '取得', '対抗', 'ポイズン',
                            '株主', '権利', '新株', '発行', '対応', '方針', '策定']

        relevant_items = items[items['item_name'].str.contains('|'.join(relevant_keywords),
                                                               case=False, na=False)]

        print(f"\nFound {len(relevant_items)} potentially relevant items:")
        print(relevant_items.to_string(index=False))

        # Save relevant items
        if not relevant_items.empty:
            items_csv = Path(__file__).parent / f"claude_2025-11-01_2164_relevant_items.csv"
            relevant_items.to_csv(items_csv, index=False, encoding='utf-8-sig')
            print(f"\nRelevant items saved to: {items_csv}")

        # Step 5: Get detailed data for relevant items
        if not relevant_items.empty:
            print(f"\n[Step 5] Fetching detailed data for relevant items...")

            item_list = relevant_items['item_name'].tolist()[:50]  # Limit to first 50 items

            placeholders = ','.join(['%s'] * len(item_list))
            detailed_query = f"""
                SELECT
                    d.fiscal_year_end,
                    d.submission_date,
                    fd.item_name,
                    fd.value,
                    fd.consolidation_type,
                    fd.period_type
                FROM financial_data fd
                JOIN documents d ON fd.document_id = d.document_id
                WHERE d.edinet_code = %s
                AND fd.item_name IN ({placeholders})
                ORDER BY d.submission_date DESC, fd.item_name
            """

            detailed_data = client.execute_dataframe_query(
                detailed_query,
                tuple([edinet_code] + item_list)
            )

            print(f"\nFound {len(detailed_data)} detailed records")

            if not detailed_data.empty:
                print("\n[Sample of Detailed Data]")
                print(detailed_data.head(50).to_string(index=False))

                detailed_csv = Path(__file__).parent / f"claude_2025-11-01_2164_detailed_data.csv"
                detailed_data.to_csv(detailed_csv, index=False, encoding='utf-8-sig')
                print(f"\nDetailed data saved to: {detailed_csv}")

        # Prepare summary for markdown
        summary = {
            'company_name': company_name,
            'securities_code': '2164',
            'edinet_code': edinet_code,
            'total_documents': len(documents),
            'takeover_defense_records': len(defense_data),
            'relevant_items': len(relevant_items),
            'query_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        print("\n" + "=" * 80)
        print("Query Summary:")
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        print("=" * 80)

        return {
            'summary': summary,
            'company': companies,
            'defense_data': defense_data,
            'documents': documents,
            'relevant_items': relevant_items,
            'detailed_data': detailed_data if not relevant_items.empty else None
        }

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

    finally:
        client.close()


if __name__ == "__main__":
    result = query_company_2164_takeover_defense()

    if result:
        print("\n✅ Query completed successfully!")
        print(f"📁 Output files created in current directory")
    else:
        print("\n❌ Query failed")
