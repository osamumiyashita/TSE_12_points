"""
EDINET Data Processing Package
有価証券報告書処理パッケージ

This package contains tools for:
- Downloading securities reports from EDINET
- Parsing XBRL/CSV data
- Importing data to PostgreSQL database
- Managing EDINET master data

Author: Claude
Created: 2025-10-26
"""

__version__ = "1.0.0"

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}

# EDINET API configuration
EDINET_API_BASE = "https://disclosure2.edinet-fsa.go.jp/api/v2"