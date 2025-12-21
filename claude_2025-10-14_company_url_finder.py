#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
LSS Company URL Finder using Web Search
Created: 2025-10-14
"""

import time
import json
from typing import Dict, List, Optional
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote

# Clean company names extracted from the Excel
COMPANIES = [
    (1, "Career Art"),
    (2, "Hitachi"),
    (3, "PREFAB"),
    (4, "CO&CO"),
    (5, "SBI Investment"),
    (6, "Ignition Point"),
    (7, "smartround"),
    (8, "HUSION"),
    (9, "Innovation Plus"),
    (10, "Crewto Inc."),
    (11, "Yoii"),
    (12, "Storage"),
    (13, "Startia Holdings"),
    (14, "WAmazing"),
    (15, "TC Consulting"),
    (16, "Nexus Agent"),
    (17, "FUNDINNO"),
    (18, "Hokusei Accounting"),
    (19, "Re-grit Partners"),
    (20, "PULSEC"),
    (21, "Mirai Works"),
    (22, "Unirobot"),
    (23, "Falcon Capital"),
    (24, "Vanguard Industries"),
    (25, "Mercoin"),
    (26, "revive"),
    (27, "First Ascent"),
    (28, "Core Aid"),
    (29, "Kasanare"),
    (30, "TechBiz"),
]

def search_company_url(company_name: str) -> Optional[str]:
    """Search for company URL using DuckDuckGo HTML version"""
    try:
        # Use DuckDuckGo HTML version for simpler parsing
        search_url = f"https://html.duckduckgo.com/html/?q={quote(company_name + ' official website')}"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        response = requests.get(search_url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')

            # Find result links
            for result in soup.find_all('a', class_='result__a'):
                href = result.get('href')
                if href and href.startswith('http'):
                    # Get the actual URL
                    return href

            # Try alternative: look for any links that might be official sites
            for link in soup.find_all('a', href=True):
                href = link['href']
                if 'http' in href and 'duckduckgo' not in href:
                    # Extract URL from redirect
                    if 'uddg=' in href:
                        import urllib.parse
                        parsed = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                        if 'uddg' in parsed:
                            return parsed['uddg'][0]

        time.sleep(1)  # Rate limiting

    except Exception as e:
        print(f"Error searching for {company_name}: {e}")

    return None

def main():
    """Search for all company URLs"""
    results = []

    print("Starting company URL search...")
    print("=" * 60)

    for company_id, company_name in COMPANIES:
        print(f"Searching for {company_id}. {company_name}...")

        url = search_company_url(company_name)

        result = {
            'id': company_id,
            'name': company_name,
            'url': url if url else 'Not found'
        }
        results.append(result)

        print(f"  → {url if url else 'Not found'}")

        # Small delay between searches
        time.sleep(0.5)

    # Save results
    output_json = 'claude_2025-10-14_company_urls.json'
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\nResults saved to {output_json}")

    # Create markdown
    output_md = 'claude_2025-10-14_company_directory.md'
    with open(output_md, 'w', encoding='utf-8') as f:
        f.write("# LSS Innovation Hub Company Directory\n\n")
        f.write("| ID | Company Name | URL |\n")
        f.write("|---:|---|---|\n")

        for result in results:
            url_str = f"[Link]({result['url']})" if result['url'] != 'Not found' else 'Not found'
            f.write(f"| {result['id']} | {result['name']} | {url_str} |\n")

    print(f"Markdown saved to {output_md}")

    # Summary
    found = sum(1 for r in results if r['url'] != 'Not found')
    print(f"\nSummary: Found {found}/{len(results)} company URLs")

if __name__ == "__main__":
    main()