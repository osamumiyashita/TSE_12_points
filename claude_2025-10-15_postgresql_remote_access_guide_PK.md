# PostgreSQL Remote Access Guide for EDINET Database

## Overview
This guide enables automatic access to the PostgreSQL EDINET database located at `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL` from any working directory, particularly from `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking`.

## Database Configuration

### Connection Parameters
```python
EDINET_DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'edinet',
    'user': 'postgres',
    'password': 'SecurePassword123!',
    'options': '-c search_path=public'
}

# Alternative connection string
EDINET_CONNECTION_STRING = "postgresql://postgres:SecurePassword123!@localhost:5432/edinet"
```

### Docker Container Information
- **Container Name**: `edinet_postgres`
- **Network**: `postgres_network`
- **Data Volume**: `./data` (persistent storage)
- **Init Scripts**: `./init` directory

## Directory Structure Reference

```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\
├── postgreSQL/                     # Main PostgreSQL directory
│   ├── .env                        # Database credentials
│   ├── claude_2025-01-13_docker-compose.yml  # Docker configuration
│   ├── data/                       # PostgreSQL data files
│   ├── init/                       # Initialization SQL scripts
│   │   └── 01_create_tables.sql
│   ├── scripts/                    # Utility scripts
│   │   ├── create_tables.sql
│   │   └── import_edinet_data.py
│   ├── analysis/                   # Analysis workspace
│   │   └── companies/              # Company-specific analysis
│   │       └── 1929_nittoc/       # Nittoc Construction data
│   └── mcp_integration/            # MCP server integration
├── duck/                           # DuckDB alternative storage
└── raw/                           # Raw EDINET data files
```

## Quick Start Commands

### 1. Check Database Status
```bash
# From any directory
docker ps | grep edinet_postgres

# Check if PostgreSQL is running
docker exec edinet_postgres pg_isready -U postgres
```

### 2. Start Database (if not running)
```bash
# Navigate to PostgreSQL directory and start
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL"
docker-compose -f claude_2025-01-13_docker-compose.yml up -d
```

### 3. Direct Database Access
```bash
# Connect via psql
docker exec -it edinet_postgres psql -U postgres -d edinet

# Run SQL commands
docker exec edinet_postgres psql -U postgres -d edinet -c "SELECT * FROM companies LIMIT 5;"
```

## Python Access Scripts

### Basic Connection Script
```python
import psycopg2
import os
from pathlib import Path

def get_edinet_connection():
    """Get connection to EDINET PostgreSQL database"""

    # Database configuration
    config = {
        'host': 'localhost',
        'port': 5432,
        'database': 'edinet',
        'user': 'postgres',
        'password': 'SecurePassword123!'
    }

    try:
        conn = psycopg2.connect(**config)
        print("Successfully connected to EDINET database")
        return conn
    except Exception as e:
        print(f"Connection failed: {e}")
        return None

def query_companies():
    """Query company data from EDINET database"""
    conn = get_edinet_connection()
    if not conn:
        return

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT edinet_code, company_name, securities_code
            FROM companies
            LIMIT 10
        """)

        results = cursor.fetchall()
        for row in results:
            print(f"EDINET: {row[0]}, Company: {row[1]}, Securities: {row[2]}")

    finally:
        conn.close()

if __name__ == "__main__":
    query_companies()
```

### Advanced Query Script with Error Handling
```python
import psycopg2
from psycopg2 import sql
import pandas as pd
from contextlib import contextmanager
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@contextmanager
def edinet_db_connection():
    """Context manager for EDINET database connection"""
    conn = None
    try:
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='edinet',
            user='postgres',
            password='SecurePassword123!'
        )
        yield conn
    except psycopg2.Error as e:
        logger.error(f"Database error: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

def fetch_financial_data(edinet_code, fiscal_year=None):
    """Fetch financial data for a specific company"""

    with edinet_db_connection() as conn:
        query = """
            SELECT
                d.fiscal_year_end,
                fd.item_name,
                fd.value,
                fd.value_numeric,
                fd.unit
            FROM financial_data fd
            JOIN documents d ON fd.document_id = d.document_id
            WHERE d.edinet_code = %s
        """

        params = [edinet_code]
        if fiscal_year:
            query += " AND d.fiscal_year_end = %s"
            params.append(fiscal_year)

        query += " ORDER BY d.fiscal_year_end DESC, fd.item_name"

        df = pd.read_sql_query(query, conn, params=params)
        return df

# Example usage
if __name__ == "__main__":
    # Fetch Nittoc Construction data (EDINET code: E00142)
    df = fetch_financial_data('E00142', '2024-03-31')
    print(df.head())
```

## Environment Setup Script

Create this script in your current working directory:

```python
# filename: claude_2025-10-15_edinet_db_setup.py
import os
import sys
from pathlib import Path

# Add EDINET PostgreSQL path to system
EDINET_BASE = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet")
POSTGRESQL_DIR = EDINET_BASE / "postgreSQL"

# Add to Python path for imports
sys.path.insert(0, str(POSTGRESQL_DIR / "scripts"))
sys.path.insert(0, str(POSTGRESQL_DIR / "utils"))

# Set environment variables
os.environ['EDINET_DB_HOST'] = 'localhost'
os.environ['EDINET_DB_PORT'] = '5432'
os.environ['EDINET_DB_NAME'] = 'edinet'
os.environ['EDINET_DB_USER'] = 'postgres'
os.environ['EDINET_DB_PASSWORD'] = 'SecurePassword123!'

# Import helper functions
try:
    from import_edinet_data import main as import_edinet
    print("EDINET import module loaded successfully")
except ImportError:
    print("Warning: Could not import EDINET modules")

def get_connection_string():
    """Get PostgreSQL connection string"""
    return (
        f"postgresql://{os.environ['EDINET_DB_USER']}:"
        f"{os.environ['EDINET_DB_PASSWORD']}@"
        f"{os.environ['EDINET_DB_HOST']}:"
        f"{os.environ['EDINET_DB_PORT']}/"
        f"{os.environ['EDINET_DB_NAME']}"
    )

print(f"EDINET Database setup complete")
print(f"Connection string: {get_connection_string()}")
```

## Common SQL Queries

### List All Companies
```sql
SELECT edinet_code, company_name, securities_code
FROM companies
ORDER BY company_name;
```

### Get Latest Financial Data
```sql
SELECT
    c.company_name,
    d.fiscal_year_end,
    fd.item_name,
    fd.value_numeric,
    fd.unit
FROM financial_data fd
JOIN documents d ON fd.document_id = d.document_id
JOIN companies c ON d.edinet_code = c.edinet_code
WHERE d.fiscal_year_end >= '2023-01-01'
ORDER BY d.fiscal_year_end DESC, c.company_name;
```

### Company HR Data (Nittoc Example)
```sql
-- Human Resource metrics for Nittoc Construction
SELECT * FROM nittoc_hr_view
WHERE fiscal_year >= '2020'
ORDER BY fiscal_year DESC;
```

## Database Maintenance

### Backup Database
```bash
# Create backup
docker exec edinet_postgres pg_dump -U postgres edinet > edinet_backup_$(date +%Y%m%d).sql

# Restore from backup
docker exec -i edinet_postgres psql -U postgres edinet < edinet_backup_20251015.sql
```

### Check Database Size
```sql
SELECT
    pg_database.datname,
    pg_size_pretty(pg_database_size(pg_database.datname)) AS size
FROM pg_database
WHERE datname = 'edinet';
```

## Troubleshooting

### Connection Issues
1. **Check Docker status**: `docker ps`
2. **Verify port availability**: `netstat -an | findstr :5432`
3. **Test connection**: `docker exec edinet_postgres pg_isready`

### Permission Issues
- Ensure Docker Desktop is running
- Check Windows Firewall settings for port 5432
- Verify .env file exists in PostgreSQL directory

### Data Import Issues
- Check CSV encoding (should be UTF-16)
- Verify EDINET code format (e.g., E00142)
- Check disk space for Docker volumes

## Integration with Current Project

To integrate with your LSS ranking system:

1. **Import this module in your scripts**:
```python
import sys
sys.path.append(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\edinet\postgreSQL")
from scripts.import_edinet_data import main
```

2. **Use connection pooling for multiple queries**:
```python
from psycopg2 import pool

connection_pool = pool.SimpleConnectionPool(
    1, 20,
    host='localhost',
    port=5432,
    database='edinet',
    user='postgres',
    password='SecurePassword123!'
)
```

3. **Create views for frequent queries**:
```sql
CREATE OR REPLACE VIEW company_rankings AS
SELECT
    c.company_name,
    c.securities_code,
    -- Add your ranking logic here
FROM companies c;
```

## Security Notes

- **Never commit .env files** to version control
- Use environment variables for production
- Consider using connection pooling for high-traffic applications
- Implement query timeouts for long-running operations
- Regular backup schedule recommended

## Additional Resources

- **PostgreSQL Docs**: `/edinet/postgreSQL/docs/`
- **MCP Integration**: `/edinet/postgreSQL/mcp_integration/README.md`
- **Analysis Scripts**: `/edinet/postgreSQL/analysis/scripts/`
- **Company Data**: `/edinet/postgreSQL/analysis/companies/`

---
*Last Updated: October 15, 2025*
*Location: G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking*