import re
from datetime import datetime
import os

# Read the combined markdown file
md_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\gcc9box\md\data_base\claude_2025-11-16_wacc_analytics_database_documentation.md"
output_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\gcc9box\md\data_base"

with open(md_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Split by table sections (starting with ## followed by table name)
# Pattern: ## table_name followed by content until next ## or end
pattern = r'## ([^\n]+)\n\n(.*?)(?=\n## |\Z)'
matches = re.findall(pattern, content, re.DOTALL)

print(f"Found {len(matches)} tables to split")

# Filter out "Table of Contents"
tables_to_process = [(name, content) for name, content in matches if name != "Table of Contents"]

print(f"Processing {len(tables_to_process)} tables (excluding TOC)")

for table_name, table_content in tables_to_process:
    # Create a clean filename from table name
    # Remove special characters and replace spaces/underscores with hyphens
    clean_name = table_name.strip()
    clean_name = re.sub(r'[<>:"/\\|?*]', '', clean_name)  # Remove invalid filename chars
    clean_name = re.sub(r'[\s_]+', '_', clean_name)  # Replace spaces/underscores with single underscore

    # Create filename
    filename = f"claude_2025-11-16_wacc_db_table_{clean_name}.md"
    filepath = os.path.join(output_dir, filename)

    # Create individual markdown file
    individual_content = f"""# Table: {table_name}

**Database:** wacc_analytics.duckdb
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

{table_content.strip()}

---

**Note:** This is an individual table documentation extracted from the complete database documentation.
"""

    # Write individual file
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(individual_content)

    print(f"Created: {filename}")

print(f"\n[SUCCESS] Split {len(tables_to_process)} tables into individual markdown files")
print(f"[OUTPUT DIR] {output_dir}")
