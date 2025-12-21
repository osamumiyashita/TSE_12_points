"""
EDINET Database Module
EDINETデータベースモジュール

Database management utilities:
- Connection management
- Table schemas
- Migration scripts
- Query builders
"""

from pathlib import Path
import psycopg2

def get_connection():
    """Get database connection"""
    from .. import DB_CONFIG
    return psycopg2.connect(**DB_CONFIG)