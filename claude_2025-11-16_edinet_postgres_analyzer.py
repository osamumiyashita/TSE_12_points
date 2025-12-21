import psycopg2
from datetime import datetime
import sys

# Database connection parameters (from EDINET_MASTER_EXECUTION_PLAN.md)
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'edinet',
    'user': 'postgres',
    'password': 'SecurePassword123!'
}

def get_database_connection():
    """Establish connection to PostgreSQL database"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"[ERROR] Cannot connect to database: {e}")
        sys.exit(1)

def get_all_schemas(conn):
    """Get all schemas in database"""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT schema_name
        FROM information_schema.schemata
        WHERE schema_name NOT IN ('information_schema', 'pg_catalog', 'pg_toast')
        ORDER BY schema_name
    """)
    schemas = [row[0] for row in cursor.fetchall()]
    cursor.close()
    return schemas

def get_tables_in_schema(conn, schema):
    """Get all tables in a schema"""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = %s
        AND table_type = 'BASE TABLE'
        ORDER BY table_name
    """, (schema,))
    tables = [row[0] for row in cursor.fetchall()]
    cursor.close()
    return tables

def get_table_columns(conn, schema, table):
    """Get column information for a table"""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            column_name,
            data_type,
            character_maximum_length,
            is_nullable,
            column_default
        FROM information_schema.columns
        WHERE table_schema = %s AND table_name = %s
        ORDER BY ordinal_position
    """, (schema, table))

    columns = []
    for row in cursor.fetchall():
        col_name, data_type, max_len, is_null, default = row

        # Format data type
        if max_len:
            type_str = f"{data_type}({max_len})"
        else:
            type_str = data_type

        columns.append({
            'name': col_name,
            'type': type_str,
            'nullable': is_null,
            'default': default
        })

    cursor.close()
    return columns

def get_table_constraints(conn, schema, table):
    """Get primary keys and foreign keys"""
    cursor = conn.cursor()

    # Get primary keys
    cursor.execute("""
        SELECT kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
        WHERE tc.table_schema = %s
            AND tc.table_name = %s
            AND tc.constraint_type = 'PRIMARY KEY'
        ORDER BY kcu.ordinal_position
    """, (schema, table))
    primary_keys = [row[0] for row in cursor.fetchall()]

    # Get foreign keys
    cursor.execute("""
        SELECT
            kcu.column_name,
            ccu.table_schema AS foreign_schema,
            ccu.table_name AS foreign_table,
            ccu.column_name AS foreign_column
        FROM information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage AS ccu
            ON ccu.constraint_name = tc.constraint_name
            AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
            AND tc.table_schema = %s
            AND tc.table_name = %s
    """, (schema, table))

    foreign_keys = []
    for row in cursor.fetchall():
        col, fk_schema, fk_table, fk_col = row
        foreign_keys.append({
            'column': col,
            'references': f"{fk_schema}.{fk_table}({fk_col})"
        })

    cursor.close()
    return primary_keys, foreign_keys

def get_table_row_count(conn, schema, table):
    """Get row count for a table"""
    cursor = conn.cursor()
    try:
        cursor.execute(f'SELECT COUNT(*) FROM "{schema}"."{table}"')
        count = cursor.fetchone()[0]
    except Exception as e:
        print(f"  [WARNING] Cannot count rows in {schema}.{table}: {e}")
        count = 0
    cursor.close()
    return count

def get_sample_record(conn, schema, table, columns):
    """Get one sample record from table"""
    cursor = conn.cursor()
    try:
        col_names = [col['name'] for col in columns]
        cols_str = ', '.join([f'"{c}"' for c in col_names])
        cursor.execute(f'SELECT {cols_str} FROM "{schema}"."{table}" LIMIT 1')
        row = cursor.fetchone()

        if row:
            record = {}
            for col_name, value in zip(col_names, row):
                record[col_name] = str(value) if value is not None else None
            return record
        return None
    except Exception as e:
        print(f"  [WARNING] Cannot get sample from {schema}.{table}: {e}")
        return None
    finally:
        cursor.close()

# Main execution
print("="*80)
print("EDINET PostgreSQL Database Analysis")
print("="*80)
print(f"Database: {DB_CONFIG['database']}")
print(f"Host: {DB_CONFIG['host']}:{DB_CONFIG['port']}")
print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)

# Connect to database
conn = get_database_connection()
print("[SUCCESS] Connected to database")

# Get all schemas
schemas = get_all_schemas(conn)
print(f"\nFound {len(schemas)} schemas: {', '.join(schemas)}")

# Store results
results = {
    'db_name': DB_CONFIG['database'],
    'db_host': DB_CONFIG['host'],
    'db_port': DB_CONFIG['port'],
    'total_schemas': len(schemas),
    'schemas': []
}

total_tables = 0

# Process each schema
for schema in schemas:
    print(f"\n{'='*80}")
    print(f"SCHEMA: {schema}")
    print(f"{'='*80}")

    tables = get_tables_in_schema(conn, schema)
    print(f"Tables in schema: {len(tables)}")

    schema_data = {
        'name': schema,
        'table_count': len(tables),
        'tables': []
    }

    total_tables += len(tables)

    for table in tables:
        print(f"\n  Processing table: {schema}.{table}")

        # Get columns
        columns = get_table_columns(conn, schema, table)
        print(f"    Columns: {len(columns)}")

        # Get constraints
        primary_keys, foreign_keys = get_table_constraints(conn, schema, table)
        print(f"    Primary keys: {len(primary_keys)}")
        print(f"    Foreign keys: {len(foreign_keys)}")

        # Get row count
        row_count = get_table_row_count(conn, schema, table)
        print(f"    Rows: {row_count:,}")

        # Get sample record
        sample = get_sample_record(conn, schema, table, columns)

        # Store table data
        schema_data['tables'].append({
            'name': table,
            'columns': columns,
            'primary_keys': primary_keys,
            'foreign_keys': foreign_keys,
            'row_count': row_count,
            'sample_record': sample
        })

    results['schemas'].append(schema_data)

conn.close()
print(f"\n{'='*80}")
print(f"Analysis complete: {len(schemas)} schemas, {total_tables} tables")
print(f"{'='*80}")

# Generate Markdown Documentation
print("\nGenerating markdown documentation...")

md_content = f"""# PostgreSQL Database Documentation: {results['db_name']}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Database:** `{results['db_name']}`
**Host:** `{results['db_host']}:{results['db_port']}`
**Total Schemas:** {results['total_schemas']}
**Total Tables:** {total_tables}
**Sample Records:** 1 per table

---

## Table of Contents

### Schemas Overview
"""

# Add schema overview to TOC
for schema_data in results['schemas']:
    md_content += f"\n#### {schema_data['name']} Schema ({schema_data['table_count']} tables)\n"
    for i, table_data in enumerate(schema_data['tables'], 1):
        safe_anchor = f"{schema_data['name']}-{table_data['name']}".lower().replace('_', '-').replace('.', '-')
        md_content += f"{i}. [{schema_data['name']}.{table_data['name']}](#{safe_anchor}) ({table_data['row_count']:,} records)\n"

md_content += "\n---\n\n"

# Add detailed documentation for each schema and table
for schema_data in results['schemas']:
    md_content += f"# Schema: {schema_data['name']}\n\n"
    md_content += f"**Tables:** {schema_data['table_count']}\n\n"
    md_content += "---\n\n"

    for table_data in schema_data['tables']:
        md_content += f"## {schema_data['name']}.{table_data['name']}\n\n"
        md_content += f"**Total Records:** {table_data['row_count']:,}\n\n"

        # Primary Keys
        if table_data['primary_keys']:
            md_content += f"**Primary Key(s):** {', '.join(table_data['primary_keys'])}\n\n"

        # Foreign Keys
        if table_data['foreign_keys']:
            md_content += "**Foreign Keys:**\n"
            for fk in table_data['foreign_keys']:
                md_content += f"- `{fk['column']}` → `{fk['references']}`\n"
            md_content += "\n"

        # Column Structure
        md_content += "### Column Structure\n\n"
        md_content += "| Column Name | Data Type | Nullable | Default | PK |\n"
        md_content += "|-------------|-----------|----------|---------|----|\n"

        for col in table_data['columns']:
            pk_marker = "✓" if col['name'] in table_data['primary_keys'] else ""
            default_str = str(col['default']) if col['default'] else ""
            md_content += f"| {col['name']} | {col['type']} | {col['nullable']} | {default_str} | {pk_marker} |\n"

        # Sample Record
        if table_data['sample_record']:
            md_content += f"\n### Sample Record (1 of {table_data['row_count']:,})\n\n"
            md_content += "| Column | Value |\n"
            md_content += "|--------|-------|\n"

            for col_name, value in table_data['sample_record'].items():
                display_value = value if value is not None else "*NULL*"
                # Escape pipe characters
                display_value = str(display_value).replace('|', '\\|')
                # Truncate very long values
                if len(display_value) > 100:
                    display_value = display_value[:97] + "..."
                md_content += f"| {col_name} | {display_value} |\n"
            md_content += "\n"
        else:
            md_content += "\n*No sample records available*\n\n"

        md_content += "---\n\n"

# Add footer
md_content += """
## Notes

- This documentation was automatically generated by analyzing the PostgreSQL database
- Each table shows only **1 sample record** for overview purposes
- NULL values are displayed as *NULL*
- Long values (>100 chars) are truncated with "..."
- Primary keys are marked with ✓
- Foreign key relationships are documented

---

## Database Configuration

```yaml
Host: localhost
Port: 5432
Database: edinet
User: postgres
```

---

**Generated by:** Claude
**Date:** """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S')

# Save markdown
output_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\gcc9box\md\data_base\claude_2025-11-16_edinet_postgres_database_documentation.md"

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(md_content)

print(f"\n[SUCCESS] Markdown documentation created!")
print(f"[OUTPUT] {output_path}")
print(f"\nSummary:")
print(f"  - {results['total_schemas']} schemas")
print(f"  - {total_tables} tables")
print(f"  - Documentation saved successfully")
