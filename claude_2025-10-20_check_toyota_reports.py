#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check Toyota's EDINET reports directly via API
"""

import requests
import json
from datetime import datetime, timedelta
import sys
import io

# Set stdout encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# EDINET API
EDINET_API_BASE = "https://disclosure2.edinet-fsa.go.jp/api/v2"
EDINET_DOC_LIST = f"{EDINET_API_BASE}/documents.json"

def check_toyota_reports():
    """Check for Toyota reports in EDINET"""

    # Toyota's EDINET code
    edinet_code = "E02144"

    print(f"Checking EDINET reports for Toyota (EDINET: {edinet_code})")
    print("="*60)

    # Check recent dates
    dates_to_check = [
        "2024-06-30",  # Most recent fiscal year end reporting
        "2024-06-28",
        "2024-06-27",
        "2024-06-26",
        "2024-06-25",
        "2023-06-30",  # Previous year
        "2023-06-29",
        "2023-06-28",
        "2023-06-27",
        "2023-06-26",
    ]

    found_reports = []

    for date in dates_to_check:
        print(f"\nChecking date: {date}")

        params = {
            "date": date,
            "type": 2  # Get metadata only
        }

        try:
            response = requests.get(EDINET_DOC_LIST, params=params, timeout=30)

            if response.status_code == 200:
                data = response.json()

                if data.get("metadata", {}).get("status") == "200":
                    results = data.get("results", [])

                    # Look for Toyota reports
                    for doc in results:
                        if doc.get("edinetCode") == edinet_code:
                            doc_type = doc.get("docTypeCode")
                            doc_desc = doc.get("docDescription", "")
                            filer_name = doc.get("filerName", "")
                            doc_id = doc.get("docID", "")

                            print(f"  FOUND: {doc_type} - {doc_desc}")
                            print(f"         Filer: {filer_name}")
                            print(f"         DocID: {doc_id}")

                            found_reports.append({
                                "date": date,
                                "type": doc_type,
                                "description": doc_desc,
                                "doc_id": doc_id
                            })
                else:
                    print(f"  API returned status: {data.get('metadata', {}).get('status')}")
            else:
                print(f"  HTTP error: {response.status_code}")

        except Exception as e:
            print(f"  Error: {e}")

    print("\n" + "="*60)
    print(f"Summary: Found {len(found_reports)} Toyota reports")

    if found_reports:
        print("\nReport types found:")
        for report in found_reports:
            print(f"  - {report['date']}: {report['type']} - {report['description']}")
            print(f"    DocID: {report['doc_id']}")

    # Also check what document types are available
    print("\n" + "="*60)
    print("Checking document type codes...")

    # Check a date we know has reports
    test_date = "2024-06-28"
    params = {"date": test_date, "type": 2}

    try:
        response = requests.get(EDINET_DOC_LIST, params=params, timeout=30)
        if response.status_code == 200:
            data = response.json()
            if data.get("metadata", {}).get("status") == "200":
                results = data.get("results", [])

                # Get unique document types
                doc_types = {}
                for doc in results[:20]:  # Check first 20 docs
                    doc_type = doc.get("docTypeCode", "")
                    doc_desc = doc.get("docDescription", "")
                    if doc_type and doc_type not in doc_types:
                        doc_types[doc_type] = doc_desc

                print(f"\nDocument types available on {test_date}:")
                for code, desc in sorted(doc_types.items()):
                    print(f"  {code}: {desc}")
    except Exception as e:
        print(f"Error checking document types: {e}")

if __name__ == "__main__":
    check_toyota_reports()