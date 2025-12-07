"""
Step-by-Step Integration Guide
================================

STEP 1: Test Database Module
-----------------------------
"""

import sys
sys.path.append('G:\\OneDrive - ジェイ・フェニックス・リサーチ株式会社\\ドキュメント\\4000_営業資料\\LSS\\ranking\\gcc9box\\gcc9box_v01')

from database import ScenarioDatabase
import pandas as pd
from datetime import datetime

print("=" * 60)
print("STEP 1: Testing Database Module")
print("=" * 60)

# Initialize database
db = ScenarioDatabase()
print("✅ Database initialized successfully")

# Test save scenario (formula mode)
test_inputs = {
    'initial_year': '2025-03',
    'revenue': 1000000000,
    'growth_rate': 5.0,
    'op_profit': 100000000,
    'margin_change': 0.5,
    'ic': 800000000,
    'ic_ratio': 80.0,
    'ic_ratio_change': -1.0,
    'tax_rate': 30.0,
    'wacc': 8.0,
    'share_index': 1000000,
    'market_cap': 5000000000,
    'market_cap_date': '2025-11-15',
    'perpetual_growth': 2.0,
    'book_value_equity': 1000000000
}

test_results = {
    'x1': 1000000000,
    'x2': 500000000,
    'growth_value_total': 300000000,
    'x14': 1800000000,
    'x15': 3200000000,
    'x16': 5000000000
}

# Save test scenario
scenario_id = db.save_scenario(
    name="Test Scenario 1",
    input_mode="formula",
    inputs=test_inputs,
    results=test_results,
    description="Test scenario for database validation"
)
print(f"✅ Saved scenario with ID: {scenario_id}")

# List scenarios
scenarios = db.list_scenarios()
print(f"✅ Found {len(scenarios)} scenario(s)")
print(scenarios)

# Load scenario
loaded = db.load_scenario(scenario_id)
print(f"✅ Loaded scenario: {loaded['scenario']['scenario_name']}")

# Clean up test
db.delete_scenario(scenario_id)
print(f"✅ Deleted test scenario")

db.close()
print("\n✅ STEP 1 COMPLETE: Database module working correctly!\n")

print("=" * 60)
print("STEP 2: Create Minimal Table Input POC")
print("=" * 60)
print("""
Next, we'll create a minimal proof-of-concept app that shows:
1. Input mode selector
2. Editable table
3. Basic calculation

This will be in a separate file: app_table_poc.py
""")
