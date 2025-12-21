# File Explanations - Ranking Project

**Generated:** 2025-12-12  
**Purpose:** Detailed explanations of each source file and document in the ranking project

---

## 1. gpt-cli.py

**Purpose:** Advanced Command Line Interface for OpenAI GPT-4/GPT-5 Models

This is a sophisticated Python command-line tool that provides both interactive and single-query modes for communicating with OpenAI's GPT models. The script creates a user-friendly interface for AI interactions directly from the terminal, supporting multiple GPT versions including GPT-4, GPT-4o, GPT-4-turbo, and the newer GPT-5 series models.

**Key Features:**
- **Interactive Mode**: Provides a continuous chat session where users can have back-and-forth conversations with the AI, maintaining conversation history throughout the session
- **Single Query Mode**: Allows one-off questions to be asked directly from the command line, useful for scripting and automation
- **Streaming Responses**: Supports real-time streaming of AI responses, displaying text as it's generated rather than waiting for the complete response
- **Model Switching**: Users can switch between different GPT models on-the-fly using the `/model` command
- **Conversation Management**: Includes commands to clear conversation history (`/clear`), save conversations to JSON files (`/save`), and view help (`/help`)
- **System Prompts**: Supports custom system prompts to set the AI's behavior and context
- **Code Generation Mode**: Special mode optimized for generating clean, well-commented code
- **Temperature Control**: Automatically adjusts temperature parameter based on the model (GPT-5 doesn't support temperature)

**Technical Implementation:**
The tool uses the OpenAI Python SDK and loads API credentials from environment variables via dotenv. It implements proper error handling, readline support for better input handling, and graceful keyboard interrupt management. The conversation history is maintained as a list of message dictionaries, allowing for context-aware responses throughout the session.

---

## 2. verify_import.py

**Purpose:** Data Verification Tool for Quarterly ROIC Database Imports

This script serves as a quality assurance tool that validates the successful import of quarterly ROIC (Return on Invested Capital) financial data into the PostgreSQL database. It performs comprehensive checks on both the current data table and historical snapshots to ensure data integrity and completeness.

**Key Verification Steps:**
- **Record Count Verification**: Checks the total number of records in the `quarterly_roic_data` table to ensure all companies were imported
- **Sample Data Display**: Retrieves and displays the top 10 companies with their key financial metrics (securities code, company name, ROIC, sales, data date) to verify data quality
- **Japanese View Testing**: Tests the bilingual query capability by accessing data through the Japanese-language view (`v_quarterly_roic_japanese`), which maps English column names to Japanese equivalents
- **Historical Data Validation**: Examines the history table to verify that snapshots are being created correctly, showing the count of records for each snapshot date
- **Data Formatting**: Presents financial data in a well-formatted table with proper number formatting (thousands separators, decimal places) and truncated company names for readability

**Database Connection:**
Connects to the local PostgreSQL `edinet` database using predefined credentials. The script provides detailed output showing the verification status of each component, making it easy to identify any issues with the data import process.

**Output Information:**
The script displays comprehensive statistics including total record counts, sample data with formatted financial metrics, snapshot dates with record counts, and confirmation that the quarterly ROIC data system is operational and ready for use. It also reminds users that they can query using either English or Japanese column names and access all 245 columns through the additional_metrics JSONB field.

---

## 3. test_import.py

**Status:** File blocked by .gitignore (likely contains sensitive test data or credentials)

This file appears to be a testing script for the data import functionality, but access is restricted by the repository's gitignore configuration, suggesting it may contain sensitive information such as database credentials, test data, or development-specific configurations that should not be version controlled.

---

## 4. import_roic_data_simple.py

**Purpose:** Simplified Quarterly ROIC Data Import from Excel to PostgreSQL

This is a streamlined version of the ROIC data import tool that focuses on importing the most critical financial metrics from the GCC9BOX.xlsm Excel file into the PostgreSQL database. It provides a more maintainable and easier-to-understand alternative to the full-featured import script.

**Core Functionality:**
- **Timestamp Extraction**: Retrieves the data timestamp from the `trading!D2` cell in the Excel workbook, which serves as the authoritative date for the financial data snapshot
- **Data Archiving**: Before importing new data, it archives the current data to the history table (`quarterly_roic_history`) with the snapshot date, ensuring historical tracking of changes
- **Selective Column Import**: Imports key financial columns (cash deposits, sales, ROIC, total assets, net assets) as dedicated database columns for fast querying
- **JSONB Storage**: Stores all 245 columns from the Excel sheet in a JSONB field (`additional_metrics`) for flexible querying of any metric without schema changes
- **Batch Processing**: Processes data in batches of 100 rows for optimal performance, with progress updates displayed during import
- **Conflict Resolution**: Uses PostgreSQL's UPSERT functionality (ON CONFLICT DO UPDATE) to handle duplicate records gracefully

**Data Processing:**
The script reads from the `ROIC_P__2__QTR_org` sheet, which contains quarterly financial data for over 4,000 Japanese companies. It intelligently handles different data types (numeric, text, datetime) and converts them appropriately for database storage. The column mapping is done dynamically by searching for specific Japanese column headers like '0期前現預金' (cash deposits), '売上高-0' (sales), and 'ROIC-0'.

**Error Handling:**
Includes comprehensive error handling with transaction rollback on failure, detailed error messages with stack traces, and cleanup of resources (database connections, Excel workbook) in finally blocks. The script provides detailed progress output showing rows processed, skipped, and final verification statistics including sample data sorted by ROIC.

---

## 5. create_tables_fixed.py

**Purpose:** Database Schema Creation for Quarterly ROIC Tables (Simplified Version)

This script creates the foundational database structure for storing quarterly ROIC financial data with a simplified schema design. It establishes tables, indexes, views, and column mappings needed for the ROIC analysis system.

**Database Objects Created:**

1. **Column Mapping Table** (`excel.column_mapping`):
   - Stores Japanese-English column name translations
   - Enables bilingual SQL queries
   - Includes data type and column order information
   - Has unique constraint on table_name + column_name_en combination

2. **Main Data Table** (`excel.quarterly_roic_data`):
   - Stores current quarterly ROIC data for all companies
   - Key columns: securities_code, company_name_jp, cash_deposits_0q, sales_0q, roic_0q, total_assets_0q, net_assets_0q
   - JSONB field `additional_metrics` for storing all other columns flexibly
   - Metadata fields: data_date, import_timestamp, updated_at
   - Unique constraint on (securities_code, data_date) to prevent duplicates

3. **History Table** (`excel.quarterly_roic_history`):
   - Mirrors the structure of the main table
   - Stores historical snapshots for trend analysis
   - Includes snapshot_date to track when data was captured
   - Unique constraint on (securities_code, snapshot_date)

4. **Indexes**:
   - Index on securities_code for fast company lookups
   - Index on data_date for time-based queries
   - Index on company_name_jp for name searches

5. **Japanese Query View** (`excel.v_quarterly_roic_japanese`):
   - Provides Japanese column aliases for key metrics
   - Allows users to query using Japanese column names
   - Maps English column names to Japanese equivalents (e.g., securities_code → "code", roic_0q → "ROIC-0")

**Design Philosophy:**
This is a "simplified version with key columns" approach where the most frequently accessed financial metrics are stored in dedicated columns for performance, while all 245 columns from the Excel source are preserved in the JSONB field for completeness. This hybrid approach balances query performance with flexibility and data completeness.

---

## 6. create_tables.py

**Purpose:** SQL Script Executor for Complete ROIC Database Schema

This script serves as a wrapper that executes a comprehensive SQL file (`create_quarterly_roic_complete_tables.sql`) to create the full database schema for quarterly ROIC data. Unlike the simplified version, this creates all 245 columns as individual database fields.

**Execution Process:**
- **SQL File Reading**: Reads the complete SQL schema file with UTF-8 encoding to handle Japanese characters
- **Statement Parsing**: Splits the SQL file by semicolons to execute each statement individually
- **Progress Tracking**: Displays progress for each type of database object being created (tables, indexes, functions, views, comments, grants)
- **Error Handling**: Catches and reports errors for each statement, with special handling for "already exists" errors (which are skipped gracefully)
- **Verification**: After execution, queries the database to verify that tables were created successfully and displays record counts

**SQL Statement Types Handled:**
- CREATE TABLE statements for main data and history tables
- INSERT statements for column mapping data
- CREATE INDEX statements for query optimization
- CREATE FUNCTION statements for Japanese column name lookup
- CREATE VIEW statements for bilingual querying
- COMMENT statements for documentation
- GRANT statements for permissions

**Output:**
Provides detailed execution feedback showing which database objects are being created, how many statements succeeded, how many errors occurred, and final verification of created tables with their record counts. This approach allows for easy maintenance and version control of the database schema as a separate SQL file.

---

## 7. import_quarterly_roic_data.py

**Purpose:** Comprehensive Quarterly ROIC Data Import with Full Column Mapping

This is the full-featured version of the ROIC data import tool that handles all 245 columns from the Excel source with explicit column mapping. It provides enterprise-grade data import functionality with historical tracking, batch processing, and comprehensive error handling.

**Column Mapping System:**
The script includes a detailed COLUMN_MAPPING dictionary that maps all 245 Japanese column headers to English database column names. This includes:
- **Balance Sheet Items** (6 quarters): Cash deposits, short-term securities, trade receivables, inventory, current assets, tangible assets, depreciable assets, land, investment securities, total assets
- **Liability Items**: Trade payables, current liabilities, short-term debt, fixed liabilities, long-term debt, total debt, total liabilities
- **Equity Items**: Net assets, shareholders' equity, minority interests, land revaluation, securities valuation, forex translation, deferred hedge
- **Operational Metrics**: Fiscal year end dates, goodwill, YYYYMM identifiers, tax rates
- **Performance Metrics**: NOPAT, excess cash, non-operating assets, invested capital, ROIC calculations, sales, various ratios
- **Test Fields**: TEST, TEST1, TEST2, TEST3, check, WACC8.jpr_num

**Advanced Features:**
- **Timestamp Management**: Extracts data date from `trading!D2` cell with fallback to current date
- **Historical Archiving**: Archives current data to history table before importing new data, with duplicate detection
- **Batch Insert Optimization**: Uses psycopg2's `execute_batch` for efficient bulk inserts (100 rows per batch)
- **Data Type Handling**: Intelligently handles dates, numerics, and strings with proper type conversion
- **Conflict Resolution**: UPSERT functionality updates existing records on conflict
- **Command-Line Arguments**: Supports `--no-archive`, `--no-clear`, and `--file` options for flexible execution

**Data Processing Pipeline:**
1. Opens Excel workbook in read-only mode with data_only=True for calculated values
2. Extracts timestamp from trading sheet
3. Archives current data to history (if enabled)
4. Clears current data table (if enabled)
5. Reads headers from row 1 of ROIC_P__2__QTR_org sheet
6. Processes each data row, mapping columns using COLUMN_MAPPING
7. Batches rows and inserts in groups of 100
8. Commits transaction and displays verification statistics

**Error Recovery:**
Includes transaction rollback on errors, detailed stack traces for debugging, and proper cleanup of database connections and Excel workbook resources in finally blocks.

---

## 8. create_quarterly_roic_complete_tables.sql

**Purpose:** Complete SQL Schema Definition for Quarterly ROIC Database

This comprehensive SQL script defines the complete database schema for storing quarterly ROIC financial data with all 245 columns explicitly defined. It serves as the authoritative schema definition that can be version controlled and executed by `create_tables.py`.

**Schema Components:**

1. **Column Mapping Table** (excel.column_mapping):
   - 245 rows of Japanese-English column mappings
   - Each mapping includes: table_name, column_name_en, column_name_jp, data_type, column_order
   - Enables bilingual querying and documentation
   - Uses ON CONFLICT DO UPDATE for idempotent execution

2. **Main Data Table** (excel.quarterly_roic_data):
   - **Core Identifiers** (2 columns): securities_code, company_name_jp
   - **Financial Metrics for 6 Quarters** (144 columns): All balance sheet, income statement, and cash flow items across 6 quarters (5q through 0q)
   - **Date Columns** (6 columns): Fiscal year end dates for each quarter
   - **Goodwill** (6 columns): Goodwill values for each quarter
   - **Year-Month Identifiers** (6 columns): YYYYMM format dates
   - **Tax Rates** (5 columns): Tax rates for 5 quarters
   - **NOPAT** (5 columns): Net Operating Profit After Tax
   - **Calculated Metrics** (70+ columns): Excess cash, non-operating assets, invested capital, ROIC calculations, IC/NW/GW metrics, sales, ratios
   - **Test Fields** (6 columns): TEST, TEST1, TEST2, TEST3, check_flag, wacc8_jpr_num
   - **Metadata** (3 columns): data_date, import_timestamp, updated_at
   - **Constraint**: Unique on (securities_code, data_date)

3. **History Table** (excel.quarterly_roic_history):
   - Identical structure to main table plus history_id and snapshot_date
   - Stores historical snapshots for trend analysis
   - Unique constraint on (securities_code, snapshot_date)

4. **Indexes**:
   - Primary indexes on securities_code, data_date, company_name_jp
   - Performance indexes on roic_0q and sales_0q for ranking queries
   - History table indexes on securities_code and snapshot_date

5. **Query Function** (excel.query_by_japanese):
   - PL/pgSQL function that translates Japanese column names to English
   - Enables dynamic query building with Japanese column names
   - Returns English column name for use in SQL queries

6. **Japanese View** (excel.v_quarterly_roic_japanese):
   - Provides Japanese column aliases for most recent quarter (0q) data
   - Includes key metrics: cash deposits, receivables, inventory, assets, liabilities, net assets, sales, ROIC, NOPAT, invested capital
   - Allows users to query using familiar Japanese financial terminology

**Design Considerations:**
- All numeric columns use NUMERIC type for precision in financial calculations
- Date columns use DATE type for fiscal year ends
- VARCHAR types for text fields with appropriate lengths
- Comprehensive comments on tables for documentation
- Permissions granted to PUBLIC for SELECT, postgres for ALL

---

## 9. EDINET_EXCEL_SCHEMA_DOCUMENTATION.md

**Purpose:** Comprehensive Documentation of Excel Schema in EDINET Database

This markdown document provides detailed documentation of the `excel` schema within the EDINET database, which stores financial ranking and analysis data for Japanese companies. It serves as a reference guide for analysts, developers, and data scientists working with the ROIC-WACC ranking system.

**Documentation Structure:**

1. **Overview and Connection Information**:
   - Database connection details (host, port, database, user)
   - Schema structure explanation (edinet, excel, public schemas)
   - Purpose and scope of the excel schema

2. **Table Documentation** (excel.roic_wacc_ranking):
   - **Statistics**: 2,918 companies with 98.2% match rate to edinet_master
   - **All 63 Columns Documented**: Each column includes name, data type, nullable status, and description
   - **Key Financial Metrics**: Market cap, revenue, operating income, operating margin, ROE, NOPAT margin, lean invested capital ratio, lean ROIC, WACC, rankings, PBR, upside potential
   - **Valuation Metrics**: PBR estimates (by ROIC-WACC and value creation models), upside calculations
   - **Cost of Capital Components**: R-squared, unlevered beta, leverage ratio, risk premium, after-tax interest rate, cost of equity
   - **Company Information**: Securities code, company names (Japanese and English), TSE industry classification, TSE section, listing date
   - **Constraints**: Primary key on id, unique constraint on securities_code

3. **History Table** (excel.roic_wacc_ranking_history):
   - Same structure as main table plus history_id and snapshot_date
   - Currently contains 2,918 records from 2025-10-30 snapshot
   - Enables trend analysis and historical comparisons

4. **Sample Data**:
   - Top 10 companies by ranking with key metrics
   - Real company examples: i-plug, ブティックス, rakumo, M&A総合HD, ワンキャリア, etc.
   - Shows typical ROIC, WACC, PBR, and upside values

5. **Relationships and Integration**:
   - Connection to public.edinet_master via securities_code
   - Integration points with edinet.financial_data_jp and public.financial_reports
   - 98.2% match rate indicates high data quality

6. **Key Metrics Explained**:
   - **ROIC**: Lean ROIC vs simple ROIC calculations, interpretation guidelines
   - **WACC**: Cost of capital and hurdle rate concepts
   - **Value Creation**: ROIC-WACC ratio, value creation ratio, enterprise value creation
   - **Valuation**: PBR actual vs estimated, upside calculation methodology

7. **Usage Examples**:
   - **Query 1**: Finding undervalued companies (upside > 100%, ROIC > WACC)
   - **Query 2**: Tracking historical ranking changes
   - **Query 3**: Industry analysis with average metrics by TSE industry

8. **Data Quality Notes**:
   - Character encoding considerations for Japanese company names
   - Null value handling guidelines
   - Unique constraint implications
   - Data freshness verification queries

9. **Maintenance Commands**:
   - Checking data freshness with MAX(updated_at)
   - Verifying data integrity (duplicate checks, orphaned records)
   - Data quality monitoring queries

**Target Audience:**
This documentation is designed for financial analysts performing ROIC-WACC analysis, database administrators maintaining the system, developers building applications on top of this data, and data scientists conducting research on Japanese company valuations.

---

## 10. check_excel_schema.py

**Purpose:** Excel Schema Structure and Data Quality Inspection Tool

This diagnostic script performs comprehensive checks on the `excel.roic_wacc_ranking` table structure and data quality. It serves as a health check tool for the ROIC-WACC ranking system, providing detailed insights into table structure, data completeness, and relationships with other database tables.

**Inspection Components:**

1. **Table Structure Analysis**:
   - Queries `information_schema.columns` for complete column metadata
   - Displays total column count (63 columns)
   - Shows detailed information for important columns: securities_code, company_name, lean_roic, wacc, pbr, upside, ranking, value_creation_ratio
   - For each column: data type with precision/scale, character length, nullable status

2. **Data Summary Statistics**:
   - Total record count in the ranking table
   - Top 10 companies by ranking with formatted display
   - Financial metrics formatted with appropriate decimal places and thousands separators

3. **Sample Data Display**:
   - Formatted table showing: Code, Company name (truncated to 30 chars), ROIC, WACC, PBR, Upside, Rank
   - Numeric values formatted with 2 decimal places
   - Handles NULL values gracefully with "N/A" display

4. **History Table Verification**:
   - Total history record count
   - List of distinct snapshot dates with record counts
   - Shows up to 5 most recent snapshots in descending order
   - Helps verify that historical archiving is working correctly

5. **Relationship Validation**:
   - Checks how many companies in roic_wacc_ranking exist in edinet_master
   - Displays match count and percentage (e.g., "2,865/2,918 companies matched")
   - Helps identify orphaned records or data quality issues

**Output Format:**
The script produces well-formatted console output with clear section headers, separator lines, and aligned columns. It uses ASCII art boxes (=== and ---) to visually separate different sections, making the output easy to read and understand.

**Use Cases:**
- **Initial Setup Verification**: Confirm that tables were created correctly with all expected columns
- **Data Quality Monitoring**: Regular checks to ensure data integrity and completeness
- **Troubleshooting**: Diagnose issues with data imports or schema changes
- **Documentation**: Generate current state reports for documentation purposes

**Error Handling:**
Includes comprehensive exception handling with detailed error messages and stack traces. Properly closes database connections in all scenarios to prevent connection leaks.

---

## 11. download_9252_kessantanshin_direct.py

**Purpose:** Direct PDF Downloader for Company 9252 (ラストワンマイル) Financial Reports from Kabutan

This script implements a direct download approach for retrieving kessan-tanshin (決算短信 - financial summary reports) PDFs from Kabutan.jp for a specific company. It uses a simpler, more reliable method than Selenium-based approaches by directly accessing PDF URLs.

**Key Features:**

1. **Direct PDF Access**:
   - Accesses Kabutan's finance page for company 9252
   - Identifies financial report links by date pattern (YY/MM/DD or YYYY/MM/DD)
   - Downloads PDFs directly without browser automation
   - Verifies Content-Type to ensure files are actually PDFs

2. **Cookie-Based Authentication**:
   - Uses browser cookie string for authenticated access
   - Includes comprehensive cookie string from browser DevTools
   - Handles session management for accessing member-only content

3. **Intelligent Link Detection**:
   - Searches for links with date patterns in text
   - Filters for links containing '/disclosures/pdf/' in href
   - Avoids duplicate downloads using seen_urls set
   - Extracts fiscal year and document ID from URL structure

4. **Filename Generation**:
   - Creates structured filenames: `{company_code}_kessan_{date}_{doc_id}.pdf`
   - Example: `9252_kessan_2024-03-15_20240315.pdf`
   - Includes date from link text and document ID from URL
   - Ensures unique, descriptive filenames

5. **Debug Capabilities**:
   - Saves HTML page to debug_page.html for inspection
   - Logs response content length and total links found
   - Displays all date-pattern links for verification
   - Helps troubleshoot link detection issues

6. **Download Management**:
   - Processes downloads with progress indicators ([1/10], [2/10], etc.)
   - Displays file size in KB after successful download
   - Implements 1-second delay between downloads for rate limiting
   - Tracks downloaded count and errors separately

7. **Error Handling**:
   - Verifies PDF Content-Type before saving
   - Catches and reports download errors without stopping
   - Provides detailed error messages for debugging
   - Continues processing remaining files after errors

**Technical Implementation:**
Uses requests library for HTTP operations, BeautifulSoup for HTML parsing, and regular expressions for date pattern matching. The script is configured specifically for company 9252 (ラストワンマイル) but can be easily adapted for other companies by changing the COMPANY_CODE constant.

**Output:**
Provides comprehensive summary showing total downloaded files, errors encountered, total processed, and the target directory path. Each download shows progress, URL, filename, and file size.

---

## 12. download_9252_kessantanshin.py

**Purpose:** Selenium-Based Financial Report PDF Downloader for Kabutan.jp

This is a more sophisticated version of the financial report downloader that uses Selenium WebDriver for browser automation. It provides a robust, class-based approach to downloading kessan-tanshin PDFs with full browser emulation and cookie management.

**Class Structure (KabutanPDFDownloader):**

1. **Initialization**:
   - Accepts company_code, download_dir, and cookies_string
   - Creates download directory structure automatically
   - Configures base URL for Kabutan finance page
   - Stores configuration for later use

2. **Cookie Management**:
   - `parse_cookie_string()`: Parses browser cookie string into dictionary
   - `load_cookies()`: Adds cookies to Selenium WebDriver session
   - Handles domain variations (.kabutan.jp vs kabutan.jp)
   - Provides warning messages for cookies that fail to load

3. **WebDriver Setup**:
   - Configures Chrome with headless mode for background operation
   - Sets up download preferences for automatic PDF downloads
   - Implements anti-detection measures (disable automation flags)
   - Uses webdriver-manager for automatic ChromeDriver installation
   - Configures window size, GPU settings, and sandbox options

4. **PDF Link Extraction**:
   - `extract_pdf_links()`: Navigates to finance page and parses HTML
   - Searches all tables for date-pattern links (YY/MM/DD or YYYY/MM/DD)
   - Builds full URLs using urljoin
   - Removes duplicate links based on date
   - Returns list of dictionaries with url, date, and type

5. **PDF URL Resolution**:
   - `follow_link_to_pdf()`: Follows links to find actual PDF URLs
   - Handles redirects to TDnet (Tokyo Stock Exchange disclosure system)
   - Checks for PDF links in page content
   - Searches for iframe/embed PDFs
   - Returns final PDF URL or None if not found

6. **Download Execution**:
   - `download_pdf()`: Downloads PDF using requests library
   - Generates structured filename with company code and date
   - Streams download in chunks (8192 bytes) for memory efficiency
   - Displays file size after successful download
   - Returns success/failure status

7. **Main Download Loop**:
   - `download_all_reports()`: Orchestrates the entire download process
   - Sets up WebDriver, extracts links, downloads each PDF
   - Returns to finance page between downloads
   - Provides progress indicators ([1/10], [2/10], etc.)
   - Tracks successful downloads and failures
   - Generates comprehensive summary report

**Advanced Features:**
- **Stealth Mode**: Modifies navigator.webdriver property to avoid detection
- **Cookie Persistence**: Loads browser cookies for authenticated access
- **Error Recovery**: Continues processing after individual download failures
- **Resource Cleanup**: Properly quits WebDriver in finally block
- **Comprehensive Logging**: Detailed output for each step of the process

**Configuration:**
Hardcoded for company 9252 (ラストワンマイル) with specific download directory and cookie string. Uses webdriver-manager to automatically download and manage ChromeDriver versions.

**Use Cases:**
- Downloading historical financial reports for analysis
- Building a local archive of company disclosures
- Automated data collection for research projects
- Backup of important financial documents

---

## 13. test_kabutan_access.py

**Status:** File blocked by .gitignore

This file is restricted by the repository's gitignore configuration, suggesting it contains sensitive testing code, credentials, or experimental functionality that should not be version controlled. It likely contains test cases for Kabutan.jp access methods, cookie handling, or authentication mechanisms.

---

## 14. web_app_development_complete_guide.md

**Status:** File blocked by .gitignore

This markdown file is blocked by gitignore, indicating it may contain proprietary development guidelines, internal documentation, or sensitive information about web application development processes. It's likely a comprehensive guide for building web applications in this project context.

---

## 15. kabutan_kessan_downloader.py

**Purpose:** Production-Grade Kessan-Tanshin Downloader with Structured Naming

This is the most sophisticated and production-ready version of the Kabutan financial report downloader. It implements intelligent fiscal year extraction, structured filename generation, and comprehensive error handling in a well-organized class structure.

**Class: KabutanKessanDownloader**

1. **Initialization and Configuration**:
   - Accepts company_code, company_name, base_dir, and cookie_string
   - Creates structured directory: `{base_dir}/{code}_{name}/data/kabutan_kessantanshin`
   - Sets up HTTP headers with User-Agent and cookies
   - Configures for production use with proper directory structure

2. **Filename Utilities**:
   - `clean_filename()`: Removes invalid characters, normalizes spaces, limits length
   - Handles special characters that cause filesystem issues
   - Ensures filenames are valid across different operating systems

3. **Fiscal Year Intelligence**:
   - `extract_fy_info()`: Parses document titles to extract fiscal year information
   - **Fiscal Year Extraction**: Identifies patterns like "2025年3月期" (FY ending March 2025)
   - **Quarter Detection**: Recognizes 通期 (full year), Q1-Q4, 中間 (interim/Q2)
   - **Consolidated Flag**: Detects 連結 (consolidated) vs standalone reports
   - **Accounting Standard**: Identifies JGAAP, IFRS, or US GAAP
   - Returns tuple: (fiscal_year, fiscal_month, quarter, consolidated, standard)

4. **Structured Filename Generation**:
   - `generate_structured_filename()`: Creates standardized filenames
   - **Format**: `{code}_FY{year}{month}_{quarter}_{standard}_{consolidated}_{date}.pdf`
   - **Example**: `9252_FY202503_Q1_JGAAP_consolidated_20251205.pdf`
   - **Benefits**: Easy sorting, filtering, and automated processing
   - **Fallbacks**: Uses "unknown" placeholders when information cannot be extracted

5. **Link Discovery**:
   - `get_kessan_links()`: Accesses Kabutan disclosures page
   - Searches for all links containing "決算短信" (kessan-tanshin)
   - Builds full URLs using urljoin
   - Returns list of dictionaries with text and url
   - Handles request exceptions gracefully

6. **PDF Download**:
   - `download_pdf()`: Downloads and saves individual PDFs
   - **Dual Naming**: Saves with both structured name and original title
   - **Structured File**: Saved in main directory for easy access
   - **Original Name**: Saved in `original_names/` subdirectory for reference
   - **Verification**: Checks Content-Type and PDF magic bytes (%PDF)
   - **Progress Display**: Shows URL, filename, and file size

7. **Batch Download**:
   - `download_all()`: Orchestrates complete download process
   - Supports optional limit parameter for testing
   - Implements 1-second rate limiting between downloads
   - Tracks successful downloads and errors separately
   - Generates comprehensive summary report

**Advanced Features:**

- **Dual File Storage**: Maintains both structured filenames for automation and original titles for human reference
- **Intelligent Parsing**: Extracts maximum information from Japanese document titles
- **Error Resilience**: Continues processing after individual failures
- **Progress Tracking**: Clear progress indicators and status messages
- **Comprehensive Reporting**: Detailed summary with file lists and error reports

**Production Readiness:**
- Proper error handling with try-except blocks
- Resource cleanup and connection management
- Configurable rate limiting to respect server resources
- Detailed logging for debugging and monitoring
- Structured directory organization for scalability

**Configuration:**
Set up for company 9252 (ラストワンマイル) with OneDrive base directory and browser cookie authentication. Can be easily adapted for other companies by modifying the configuration constants.

---

## 16. edinet_9252_results.png & edinet_results.png

**Purpose:** Visual Documentation of EDINET Search Results

These PNG image files contain screenshots or visual documentation of EDINET (Electronic Disclosure for Investors' NETwork) search results. EDINET is Japan's official system for corporate disclosure documents.

**Likely Contents:**
- **edinet_9252_results.png**: Search results specifically for company 9252 (ラストワンマイル), showing available financial reports, disclosure documents, and filing history
- **edinet_results.png**: General EDINET search results, possibly showing multiple companies or a broader search query

**Use Cases:**
- Documentation of available reports for a specific company
- Reference for data availability and coverage
- Visual guide for manual EDINET searches
- Comparison of EDINET vs Kabutan data sources

These images serve as reference materials for understanding what financial documents are available through EDINET and how they compare to Kabutan sources.

---

## 17. compare_pdf_excel.py

**Purpose:** PDF-to-Excel Conversion Verification Tool

This sophisticated comparison script validates the accuracy of PDF-to-Excel conversions by performing cell-by-cell comparisons between source PDF content and generated Excel files. It's specifically designed for the battery storage system comparison document (徳業・Huawei・CATL蓄電池比較一覧).

**Comparison Methodology:**

1. **PDF Content Definition**:
   - Hardcoded PDF content structure in Python dictionary
   - Includes title, headers, and 15 data rows
   - Each row contains: 項目 (item), Deye, Huawei, CATL columns
   - Preserves complex multi-line text and special characters

2. **Excel Data Extraction**:
   - Uses openpyxl to read Excel file
   - Extracts all cell values into dictionary keyed by (row, col)
   - Converts all values to strings for comparison
   - Handles empty cells gracefully

3. **Comparison Logic**:
   - **Title Comparison**: Checks row 1, column 1
   - **Header Comparison**: Validates 4 column headers in row 2
   - **Data Row Comparison**: Compares 15 rows × 4 columns = 60 cells
   - **Character Normalization**: Handles variant characters (e.g., ⾧ → 長)
   - **Truncation for Display**: Shows first 100 characters of mismatches

4. **Metrics Calculated**:
   - Total cells compared (65 cells total)
   - Number of exact matches
   - Number of differences found
   - Accuracy percentage (matches / total × 100)

5. **Report Generation**:
   - Creates comprehensive Markdown report
   - **Summary Section**: Statistics table with counts and accuracy
   - **Structure Verification**: Status of title, headers, and data rows
   - **Row-by-Row Comparison**: Visual table with ✅/❌ indicators
   - **Differences Table**: Detailed list of mismatches with PDF and Excel content
   - **Character-Level Notes**: Documents known character variant issues
   - **Conclusion**: Overall verification status (PASSED or COMPLETED WITH NOTES)

6. **Output Files**:
   - Markdown report: `PDF_Excel_Comparison_Report_{timestamp}.md`
   - Saved in same directory as source files
   - Timestamped for version tracking

**Special Handling:**
- **Japanese Text**: Properly handles multi-byte characters and special symbols
- **Variant Characters**: Normalizes Unicode variants (U+2FA7 vs U+9577 for 長)
- **Line Breaks**: Handles multi-line cell content in comparisons
- **Pipe Characters**: Escapes | characters in Markdown tables

**Use Cases:**
- **Quality Assurance**: Verify accuracy of PDF-to-Excel conversions
- **Data Validation**: Ensure no information was lost or corrupted
- **Process Documentation**: Create audit trail for conversion process
- **Error Detection**: Identify systematic issues in conversion tools

**Technical Details:**
- Uses openpyxl for Excel reading (not writing)
- Generates GitHub-flavored Markdown with tables and emoji
- Handles file paths with Japanese characters (OneDrive paths)
- Includes timestamp in both report content and filename

**Verification Results:**
The script is designed to achieve 100% accuracy for properly converted files, with clear identification of any discrepancies for manual review and correction.

---

## Summary

This collection of files represents a comprehensive financial data analysis system focused on:

1. **Data Import**: Multiple approaches to importing quarterly ROIC data from Excel to PostgreSQL
2. **Database Management**: Complete schema creation and maintenance tools
3. **Data Verification**: Quality assurance and validation scripts
4. **Document Retrieval**: Automated downloading of financial reports from Kabutan.jp
5. **AI Integration**: Command-line interface for GPT models
6. **Data Validation**: PDF-to-Excel conversion verification
7. **Documentation**: Comprehensive schema documentation and usage guides

The system is designed for financial analysts working with Japanese company data, providing tools for data collection, storage, analysis, and verification with a focus on ROIC (Return on Invested Capital) metrics and company rankings.
