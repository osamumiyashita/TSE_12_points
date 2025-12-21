#!/usr/bin/env python3
"""
Analyze company 2164 data and extract key information for Obsidian MD

Author: Claude
Date: 2025-11-01
"""

import pandas as pd
import json
from pathlib import Path

def analyze_company_2164():
    """Analyze the CSV data and extract key information"""

    base_path = Path(__file__).parent

    # Load data
    print("Loading data files...")
    try:
        defense_df = pd.read_csv(base_path / "claude_2025-11-01_2164_takeover_defense.csv")
        gov_df = pd.read_csv(base_path / "claude_2025-11-01_2164_governance_items.csv")
        detail_df = pd.read_csv(base_path / "claude_2025-11-01_2164_governance_detail.csv")

        with open(base_path / "claude_2025-11-01_2164_summary.json", 'r', encoding='utf-8') as f:
            summary = json.load(f)

        print(f"\nLoaded:")
        print(f"  - {len(defense_df)} takeover defense records")
        print(f"  - {len(gov_df)} governance items")
        print(f"  - {len(detail_df)} detailed records")

        # Analyze takeover defense data
        print("\n" + "=" * 80)
        print("TAKEOVER DEFENSE ANALYSIS")
        print("=" * 80)

        # Show key text blocks
        text_blocks = defense_df[defense_df['element_name_jp'].str.contains('テキストブロック', na=False)]
        print(f"\nFound {len(text_blocks)} text blocks")

        for idx, row in text_blocks.iterrows():
            print(f"\n[{row['element_name_jp']}]")
            print(f"Fiscal Year: {row['fiscal_year_end']}")
            print(f"Submission Date: {row['submission_date']}")
            print(f"Value Length: {row['value_length']} characters")
            if pd.notna(row['value']) and len(str(row['value'])) < 2000:
                print(f"Content: {row['value'][:500]}...")

        # Check for specific keywords in values
        print("\n" + "=" * 80)
        print("KEYWORD ANALYSIS IN VALUES")
        print("=" * 80)

        keywords = ['買収防衛', '新株予約権', 'ポイズンピル', '敵対的']

        for kw in keywords:
            matching = defense_df[defense_df['value'].str.contains(kw, na=False, case=False)]
            if len(matching) > 0:
                print(f"\n'{kw}' found in {len(matching)} records:")
                for idx, row in matching.iterrows():
                    print(f"  - {row['element_name_jp']}: {row['value'][:200] if pd.notna(row['value']) else 'N/A'}...")

        # Analyze governance items
        print("\n" + "=" * 80)
        print("GOVERNANCE STRUCTURE ANALYSIS")
        print("=" * 80)

        # Major shareholders
        shareholder_items = gov_df[gov_df['element_name_jp'].str.contains('株主|大株主', na=False, case=False)]
        print(f"\nShareholder-related items: {len(shareholder_items)}")
        print(shareholder_items[['element_name_jp', 'occurrence_count']].to_string(index=False))

        # Directors and officers
        officer_items = gov_df[gov_df['element_name_jp'].str.contains('取締役|役員|監査', na=False, case=False)]
        print(f"\nOfficer/Director-related items: {len(officer_items)}")
        print(officer_items[['element_name_jp', 'occurrence_count']].to_string(index=False))

        # Stock options
        stock_option_items = gov_df[gov_df['element_name_jp'].str.contains('新株|ストック', na=False, case=False)]
        print(f"\nStock option-related items: {len(stock_option_items)}")
        print(stock_option_items[['element_name_jp', 'occurrence_count']].to_string(index=False))

        # Get detailed values for key items
        print("\n" + "=" * 80)
        print("DETAILED VALUES ANALYSIS")
        print("=" * 80)

        key_items = [
            '会社の支配に関する基本方針',
            'コーポレート・ガバナンスの概要',
            '新株予約権等に関する注記'
        ]

        for item_name in key_items:
            matching = detail_df[detail_df['element_name_jp'].str.contains(item_name, na=False, case=False)]
            if len(matching) > 0:
                print(f"\n[{item_name}]")
                print(f"Found {len(matching)} records")
                latest = matching.sort_values('submission_date', ascending=False).iloc[0]
                print(f"Latest submission: {latest['submission_date']}")
                if pd.notna(latest['value']):
                    value_preview = str(latest['value'])[:1000]
                    print(f"Value preview:\n{value_preview}...")

        return {
            'summary': summary,
            'defense_df': defense_df,
            'gov_df': gov_df,
            'detail_df': detail_df,
            'text_blocks': text_blocks
        }

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    result = analyze_company_2164()
    if result:
        print("\n" + "=" * 80)
        print("Analysis completed successfully!")
        print("=" * 80)
