# EDINET Data Processing System
有価証券報告書データ処理システム

## 📁 Directory Structure

```
edinet/
├── __init__.py              # Package initialization
├── README.md                # This file
│
├── 📥 downloaders/          # Download utilities
│   ├── API-based downloaders
│   ├── Selenium scrapers
│   └── Bulk download tools
│
├── 📊 importers/            # Data import tools
│   ├── CSV importers
│   ├── XBRL parsers
│   └── Master data importers
│
├── 🗄️ database/             # Database management
│   ├── Connection utilities
│   ├── Migration scripts
│   └── Schema definitions
│
├── 🛠️ utils/                # Common utilities
│   ├── EDINET code loaders
│   ├── File handlers
│   └── Helper functions
│
├── 📚 docs/                 # Documentation
│   ├── API guides
│   ├── Setup instructions
│   └── Usage examples
│
├── ⚙️ config/               # Configuration
│   └── Environment files
│
└── 💾 data/                 # Data files
    ├── Master lists
    └── Downloaded data
```

## 🚀 Quick Start

### 1. Database Setup

```python
from edinet.database import get_connection

# Get database connection
conn = get_connection()
```

### 2. Download Securities Reports

```python
from edinet.downloaders import edinet_api_downloader

# Download reports for a company
downloader = EDINETDownloader()
downloader.download_company("E00142")  # EDINET code
```

### 3. Import Data to Database

```python
from edinet.importers import csv_importer

# Import CSV data
importer = CSVImporter()
importer.import_file("path/to/data.csv")
```

## 📋 File Organization

### Downloaders (`/downloaders`)

| File | Purpose |
|------|---------|
| `edinet_api_smart_downloader.py` | Smart API-based downloader with retry logic |
| `edinet_bulk_downloader.py` | Bulk download multiple companies |
| `edinet_selenium_rpa.py` | Browser automation for web downloads |
| `edinet_selenium_working.py` | Working Selenium scraper |
| `quick_edinet_download.py` | Quick download utility |

### Importers (`/importers`)

| File | Purpose |
|------|---------|
| `universal_edinet_csv_importer.py` | Universal CSV importer |
| `import_edinet_master_data.py` | Master data importer |
| `import_y_company_edinet_data.py` | Company-specific importer |

### Database (`/database`)

| File | Purpose |
|------|---------|
| `edinet_postgresql_client.py` | PostgreSQL client utilities |
| `update_edinet_master.py` | Master data updater |

### Documentation (`/docs`)

| File | Content |
|------|---------|
| `edinet_api_smart_guide.md` | API usage guide |
| `edinet_bulk_csv_download_guide.md` | Bulk download instructions |
| `EDINET_FULL_README.md` | Comprehensive documentation |

## 🗄️ Database Schema

### Main Tables

1. **import_history** - Unified import tracking
2. **edinet_master** - Company master data
3. **financial_reports** - Financial report data
4. **document_metadata** - Document metadata

### Views

- `edinet_master_history` - Historical master data
- `v_current_listed_companies` - Current listed companies
- `v_financial_data_summary` - Financial data summary

## 🔧 Configuration

Database settings are in `__init__.py`:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "edinet",
    "user": "postgres",
    "password": "SecurePassword123!"
}
```

## 📊 Common Tasks

### Download All Reports for a Company

```bash
cd edinet/downloaders
python edinet_bulk_downloader.py --edinet-code E00142
```

### Update Master Data

```bash
cd edinet/database
python update_edinet_master.py
```

### Import CSV Data

```bash
cd edinet/importers
python universal_edinet_csv_importer.py --file data.csv
```

## 🔄 Migration History

- **2025-10-26**: Reorganized into modular structure
- **2025-10-26**: Created unified `import_history` table
- **2025-10-26**: Migrated from flat file structure

## 📝 Notes

- All scripts maintain backward compatibility
- Database views ensure existing queries still work
- Original data backed up in `edinet_master_history_old_20251026`

## 🤝 Contributing

When adding new EDINET-related scripts:

1. Place in appropriate subdirectory
2. Follow naming convention: `claude_YYYY-MM-DD_description.py`
3. Update this README
4. Add proper docstrings

## 📞 Support

For issues or questions, check:
- `/docs` folder for detailed guides
- Database logs in `/migration_logs`
- Backup files in `/database_backups`

---
Created: 2025-10-26
Last Updated: 2025-10-26