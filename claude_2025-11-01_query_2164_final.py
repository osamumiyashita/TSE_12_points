#!/usr/bin/env python3
"""
Query EDINET database for company 2164 takeover defense measures
Uses actual table structure: complete_financial_reports and edinet_master

Author: Claude
Date: 2025-11-01
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import pandas as pd
from pathlib import Path
import json

DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'edinet',
    'user': 'postgres',
    'password': 'SecurePassword123!'
}

def query_2164_takeover_defense():
    """Query for company 2164 takeover defense information"""

    try:
        print("=" * 80)
        print("EDINET Database Query: Company 2164 - Takeover Defense Measures")
        print("=" * 80)

        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        # Step 1: Find company info
        print("\n[Step 1] Finding company with securities code 2164...")
        cursor.execute("""
            SELECT edinet_code, company_name_jp, company_name_en, securities_code,
                   industry_type, address, fiscal_year_end, capital_amount
            FROM edinet_master
            WHERE securities_code = '2164'
        """)

        companies = cursor.fetchall()
        if not companies:
            print("No company found with securities code 2164")
            return None

        company = companies[0]
        print(f"\nFound: {company['company_name_jp']}")
        print(f"English: {company['company_name_en']}")
        print(f"EDINET Code: {company['edinet_code']}")
        print(f"Industry: {company['industry_type']}")
        print(f"Address: {company['address']}")
        print(f"Fiscal Year End: {company['fiscal_year_end']}")
        print(f"Capital: {company['capital_amount']:,} yen" if company['capital_amount'] else "Capital: N/A")

        edinet_code = company['edinet_code']
        company_name = company['company_name_jp']

        # Step 2: Search for takeover defense data
        print(f"\n[Step 2] Searching for takeover defense information...")

        keywords = [
            '買収防衛',
            '買収',
            '防衛策',
            'takeover defense',
            'ポイズンピル',
            '株主権利',
            '対抗措置',
            '敵対的買収',
            '新株予約権'
        ]

        # Build query with multiple ILIKE conditions using proper parameterization
        conditions_parts = []
        params = [edinet_code]

        for kw in keywords:
            conditions_parts.append("element_name_jp ILIKE %s OR value ILIKE %s")
            params.extend([f'%{kw}%', f'%{kw}%'])

        where_conditions = " OR ".join(conditions_parts)

        query = f"""
            SELECT
                cfr.fiscal_year_end,
                cfr.submission_date,
                cfr.element_name_jp,
                cfr.value,
                cfr.period_type,
                cfr.period_label_jp,
                LENGTH(cfr.value) as value_length
            FROM complete_financial_reports cfr
            WHERE cfr.edinet_code = %s
            AND ({where_conditions})
            ORDER BY cfr.submission_date DESC, cfr.element_name_jp
        """

        cursor.execute(query, tuple(params))
        defense_data = cursor.fetchall()

        print(f"\nFound {len(defense_data)} records related to takeover defense")

        if defense_data:
            df = pd.DataFrame(defense_data)
            print("\n[Takeover Defense Data Preview]")
            print(df[['fiscal_year_end', 'submission_date', 'element_name_jp', 'value_length']].to_string(index=False))

            # Save detailed data
            output_csv = Path(__file__).parent / "claude_2025-11-01_2164_takeover_defense.csv"
            df.to_csv(output_csv, index=False, encoding='utf-8-sig')
            print(f"\n Saved to: {output_csv}")

        # Step 3: Get all recent documents
        print(f"\n[Step 3] Getting recent submissions...")
        cursor.execute("""
            SELECT DISTINCT
                fiscal_year_end,
                submission_date,
                COUNT(*) as record_count
            FROM complete_financial_reports
            WHERE edinet_code = %s
            GROUP BY fiscal_year_end, submission_date
            ORDER BY submission_date DESC
            LIMIT 10
        """, (edinet_code,))

        documents = cursor.fetchall()
        print(f"\nFound {len(documents)} recent submissions:")
        df_docs = pd.DataFrame(documents)
        print(df_docs.to_string(index=False))

        # Step 4: Search for all governance-related items
        print(f"\n[Step 4] Searching for governance-related items...")

        governance_keywords = [
            'コーポレートガバナンス',
            'コーポレート・ガバナンス',
            '株主総会',
            '取締役',
            '監査役',
            '役員',
            '支配',
            '株式',
            '議決権',
            '大株主'
        ]

        gov_conditions_parts = []
        gov_params = [edinet_code]

        for kw in governance_keywords:
            gov_conditions_parts.append("element_name_jp ILIKE %s")
            gov_params.append(f'%{kw}%')

        gov_conditions = " OR ".join(gov_conditions_parts)

        gov_query = f"""
            SELECT DISTINCT
                element_name_jp,
                COUNT(*) as occurrence_count,
                MAX(submission_date) as latest_date
            FROM complete_financial_reports
            WHERE edinet_code = %s
            AND ({gov_conditions})
            GROUP BY element_name_jp
            ORDER BY occurrence_count DESC
            LIMIT 50
        """

        cursor.execute(gov_query, tuple(gov_params))
        gov_items = cursor.fetchall()

        print(f"\nFound {len(gov_items)} governance-related items:")
        df_gov = pd.DataFrame(gov_items)
        if not df_gov.empty:
            print(df_gov.to_string(index=False))

            # Save governance items
            gov_csv = Path(__file__).parent / "claude_2025-11-01_2164_governance_items.csv"
            df_gov.to_csv(gov_csv, index=False, encoding='utf-8-sig')
            print(f"\n Saved to: {gov_csv}")

        # Step 5: Get detailed governance data
        if gov_items:
            print(f"\n[Step 5] Fetching detailed governance data...")

            # Get top 20 items
            top_items = [item['element_name_jp'] for item in gov_items[:20]]
            placeholders = ','.join(['%s'] * len(top_items))

            detail_query = f"""
                SELECT
                    fiscal_year_end,
                    submission_date,
                    element_name_jp,
                    value,
                    period_label_jp
                FROM complete_financial_reports
                WHERE edinet_code = %s
                AND element_name_jp IN ({placeholders})
                ORDER BY submission_date DESC, element_name_jp
                LIMIT 200
            """

            cursor.execute(detail_query, tuple([edinet_code] + top_items))
            detailed_data = cursor.fetchall()

            if detailed_data:
                df_detail = pd.DataFrame(detailed_data)
                print(f"\nRetrieved {len(df_detail)} detailed records")

                # Save detailed data
                detail_csv = Path(__file__).parent / "claude_2025-11-01_2164_governance_detail.csv"
                df_detail.to_csv(detail_csv, index=False, encoding='utf-8-sig')
                print(f" Saved to: {detail_csv}")

        # Summary
        summary = {
            'query_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
            'company_name_jp': company_name,
            'company_name_en': company['company_name_en'],
            'securities_code': '2164',
            'edinet_code': edinet_code,
            'industry': company['industry_type'],
            'takeover_defense_records': len(defense_data) if defense_data else 0,
            'total_submissions': len(documents),
            'governance_items': len(gov_items)
        }

        print("\n" + "=" * 80)
        print("Query Summary:")
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        print("=" * 80)

        # Save summary as JSON
        summary_json = Path(__file__).parent / "claude_2025-11-01_2164_summary.json"
        with open(summary_json, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        print(f"\nSummary saved to: {summary_json}")

        cursor.close()
        conn.close()

        return {
            'company': company,
            'defense_data': defense_data,
            'documents': documents,
            'governance_items': gov_items,
            'summary': summary
        }

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting query...")
    result = query_2164_takeover_defense()

    if result:
        print("\nQuery completed successfully!")
        print("Output files created:")
        print("  - claude_2025-11-01_2164_takeover_defense.csv")
        print("  - claude_2025-11-01_2164_governance_items.csv")
        print("  - claude_2025-11-01_2164_governance_detail.csv")
        print("  - claude_2025-11-01_2164_summary.json")
    else:
        print("\nQuery failed")
