# EDINET Database Relationships
EDINETデータベース関係図

**Created**: 2025-10-26
**Status**: ✅ IMPLEMENTED

## 📊 Database Schema with edinet_master as Hub

```
                           ┌─────────────────────────┐
                           │    edinet_master        │
                           │  (Central Hub Table)    │
                           ├─────────────────────────┤
                           │ • edinet_code (PK)      │
                           │ • securities_code       │
                           │ • company_name_jp       │
                           │ • company_name_en       │
                           │ • industry_type         │
                           └──────────┬──────────────┘
                                      │
                    ┌─────────────────┼─────────────────┬──────────────────┐
                    │                 │                 │                  │
                    ▼                 ▼                 ▼                  ▼
    ┌────────────────────┐  ┌──────────────────┐  ┌───────────────┐  ┌──────────────────┐
    │  import_history    │  │ financial_reports │  │document_meta  │  │master_history_old│
    ├────────────────────┤  ├──────────────────┤  ├───────────────┤  ├──────────────────┤
    │ • id (PK)          │  │ • id (PK)        │  │ • id (PK)     │  │ • id (PK)        │
    │ • edinet_code (FK) │  │ • edinet_code(FK)│  │ • edinet_code │  │ • edinet_code(FK)│
    │ • file_name        │  │ • element_id     │  │   (FK)        │  │ • change_type    │
    │ • import_type      │  │ • element_name_jp│  │ • doc_id      │  │ • created_at     │
    │ • records_imported │  │ • value          │  │ • status      │  │ • old_values     │
    │ • status          │  │ • period_type    │  │               │  │ • new_values     │
    └────────────────────┘  └──────────────────┘  └───────────────┘  └──────────────────┘
```

## 🔗 Foreign Key Relationships

All tables now connect through `edinet_master` as the central hub:

| Child Table | Foreign Key | Parent Table | Constraint Name |
|------------|-------------|--------------|-----------------|
| `import_history` | edinet_code | `edinet_master` | fk_import_history_edinet_master |
| `financial_reports` | edinet_code | `edinet_master` | fk_financial_reports_edinet_master |
| `document_metadata` | edinet_code | `edinet_master` | fk_document_metadata_edinet_master |
| `edinet_master_history_old_20251026` | edinet_code | `edinet_master` | fk_master_history_old_edinet_master |

## 📈 Benefits of Hub Architecture

### 1. **Single Source of Truth**
   - All company information centralized in `edinet_master`
   - No duplicate company data across tables

### 2. **Easy Joins**
   ```sql
   -- Example: Get all data for a company
   SELECT
       em.company_name_jp,
       ih.file_name,
       ih.records_imported,
       COUNT(fr.id) as total_reports
   FROM edinet_master em
   LEFT JOIN import_history ih ON em.edinet_code = ih.edinet_code
   LEFT JOIN financial_reports fr ON em.edinet_code = fr.edinet_code
   WHERE em.securities_code = '1301'
   GROUP BY em.company_name_jp, ih.file_name, ih.records_imported;
   ```

### 3. **Referential Integrity**
   - Cannot have orphaned records
   - All EDINET codes must exist in master table
   - ON DELETE SET NULL prevents cascading deletions

### 4. **Performance**
   - Indexes on all foreign key columns
   - Faster JOIN operations
   - Optimized query execution

## 🔍 Useful Queries

### Get Company Overview
```sql
SELECT
    em.*,
    COUNT(DISTINCT ih.id) as import_count,
    COUNT(DISTINCT fr.id) as report_count,
    MAX(ih.import_date) as last_import
FROM edinet_master em
LEFT JOIN import_history ih ON em.edinet_code = ih.edinet_code
LEFT JOIN financial_reports fr ON em.edinet_code = fr.edinet_code
GROUP BY em.edinet_code;
```

### Find Companies with Recent Imports
```sql
SELECT
    em.company_name_jp,
    em.securities_code,
    ih.file_name,
    ih.records_imported,
    ih.import_date
FROM edinet_master em
INNER JOIN import_history ih ON em.edinet_code = ih.edinet_code
WHERE ih.status = 'success'
ORDER BY ih.import_date DESC
LIMIT 10;
```

### Analyze TextBlock Content
```sql
SELECT
    em.company_name_jp,
    fr.element_name_jp,
    LENGTH(fr.value) as content_length
FROM edinet_master em
INNER JOIN financial_reports fr ON em.edinet_code = fr.edinet_code
WHERE fr.element_id LIKE '%TextBlock%'
AND fr.element_id LIKE '%Sustainability%'
ORDER BY LENGTH(fr.value) DESC;
```

## 📋 Table Statistics

| Table | Records | Connected to Hub |
|-------|---------|-----------------|
| `edinet_master` | 9,087 | ✅ Hub Table |
| `import_history` | 9,329 | ✅ Connected |
| `financial_reports` | 27,514 | ✅ Connected |
| `edinet_master_history_old_20251026` | 9,087 | ✅ Connected |
| `document_metadata` | 0 | ✅ Connected |

## 🚀 Next Steps

1. **Use JOIN queries** through `edinet_master` for all analysis
2. **Add new companies** to `edinet_master` first before importing data
3. **Maintain referential integrity** - always check master table first

---

The database is now properly normalized with `edinet_master` as the central hub for all company-related data!