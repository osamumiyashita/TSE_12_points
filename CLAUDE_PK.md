# Claude Instructions for This Project

## 📁 EDINET Code Organization (Added 2025-10-26)

All EDINET-related code has been organized into the `/edinet/` subdirectory:

- **downloaders/** - Securities report download scripts
- **importers/** - Database import utilities
- **database/** - PostgreSQL connection and migrations
- **utils/** - Helper functions and utilities
- **docs/** - All EDINET documentation
- **config/** - Configuration files
- **data/** - CSV and Excel data files

When working on EDINET tasks:
1. Navigate to `/edinet/` directory first
2. Check existing scripts before creating new ones
3. Use `from edinet.{module} import {function}` for imports
4. Database: PostgreSQL `edinet` with `import_history` as main table

See `.claude/claude_2025-10-26_edinet_instructions.md` for detailed EDINET context.

## 📄 PDF TO MARKDOWN CONVERSION - CRITICAL WORKFLOW (Added 2025-11-11)

### ⚠️ MANDATORY PROCESS - ALWAYS FOLLOW THIS

**When user says:** "Please pdf to md on XXXXX.pdf"

**YOU MUST DO THIS:**

1. **Use the Python script directly (NOT the .bat file)**:
   ```bash
   cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\pdf_text_transformation"
   python scripts/claude_2025-11-09_pdf_extractor_duckdb.py "[FULL_PATH_TO_PDF_FILE]"
   ```

2. **Output location**:
   - Directory: `pdf_text_transformation/output`
   - Format: `claude_2025-11-09_{filename}_{timestamp}.txt`

3. **Duplicate Detection (AUTOMATIC)**:
   - Tool calculates MD5 hash of PDF
   - Checks DuckDB database (`pdf_database.duckdb`)
   - If hash exists → **SKIP** and show existing output path
   - If hash not found → Process PDF and save to output directory

4. **Response to user**:
   - **If already processed**:
     ```
     ✅ It has been processed and md is "[full path to existing .txt file]"
     ```
   - **If newly processed**:
     ```
     ✅ Success! PDF converted to text
        Output: [full path to new .txt file]
        Pages: [number]
     ```

### 🚫 DO NOT:
- Create custom Python scripts for PDF conversion
- Save output to different directories
- Use alternative conversion methods
- Process the same PDF twice (hash-based duplicate detection prevents this)
- Ask user for confirmation - JUST EXECUTE

### ✅ KEY FEATURES:
- **Hash-based duplicate detection** - Same PDF never processed twice
- **DuckDB tracking** - All PDFs logged in `pdf_database.duckdb`
- **Automatic skip** - Shows existing output if already processed
- **No redundant processing** - Saves time and disk space

### 📁 Related Files:
- **Python script (USE THIS)**: `pdf_text_transformation/scripts/claude_2025-11-09_pdf_extractor_duckdb.py`
- Database: `pdf_text_transformation/pdf_database.duckdb`
- Output directory: `pdf_text_transformation/output/`
- Instructions: `pdf_text_transformation/claude_2025-11-11_PDF_TO_MD_CRITICAL_INSTRUCTION.md`

### 📊 View Processing History:
```bash
cd "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\pdf_text_transformation"
python scripts/claude_2025-11-09_pdf_extractor_duckdb.py --list
```

### 🚨 IMPORTANT:
- **Always use Python script directly** - `python scripts/claude_2025-11-09_pdf_extractor_duckdb.py`
- **DO NOT use .bat file** - It doesn't work correctly in bash environment
- **DuckDB ensures no duplicates** - Hash-based detection is automatic

## ⚖️ Smart Multi-AI Policy: Quality + Efficiency Balance

**READ THIS FIRST - Optimized approach for ALL tasks**

### 🚀 Quick Decision Framework (5-Second Rule)

**CLAUDE SOLO (Fast & Efficient):**
- ⚡ Quick ops (<5 min): File operations, simple edits, basic questions
- 🎯 Single skill: Pure coding, file management, straightforward analysis
- 🔄 Repetitive: Following patterns, routine operations
- ⏰ Time-sensitive: User needs immediate results

**MULTI-AI COLLABORATION (High Quality):**
- 🧩 Complex multi-component: Coding + docs + analysis
- 🔬 Research-heavy: Multiple perspectives needed
- 📊 Critical deliverables: High-stakes projects
- 👥 User requests: Explicitly asks for collaborative approach

### Multi-AI Collaboration Process (When Triggered)

**AI Strengths:**
- **Claude**: Code analysis, file ops, system integration, complex reasoning
- **ChatGPT**: Content generation, documentation, creative writing
- **Gemini**: Data analysis, research, multimodal processing, visualization

**Collaboration Plan:**
1. 📋 **Quick Assessment**: Use decision framework above
2. 🎯 **Task Decomposition**: Break down by AI strengths
3. ⚙️ **MCP Coordination**: Use gemini-cli, cipher, supermemory
4. ✅ **Execute**: Seamless handoffs and quality checks

### Available MCP Infrastructure:
- `.mcp.json` configured with gemini-cli, cipher, supermemory
- MCP servers ready for multi-AI coordination
- Persistent memory and encrypted data handling

### Remember:
- This is NOT optional - it's the required workflow
- Always create a collaboration plan before starting work
- Leverage each AI's unique strengths
- Use MCP tools for coordination

For detailed policy, see: `.claude/MCP_COLLABORATION_POLICY.md`

## 🔧 MANDATORY FILE NAMING DIRECTIVE

**CRITICAL**: ALL files created by Claude must follow the naming convention specified in:
`G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\0000_prompt\0000_sample_master\1_prompt\master\core\claude_2025-08-05_ai-core-naming_directive.md`

**Required Format**: `claude_YYYY-MM-DD_descriptor1_descriptor2_descriptor3.[extension]`

**NO EXCEPTIONS**:
- This applies to ALL file types: .md, .html, .py, .js, .json, .csv, .xml, .txt, etc.
- Must be enforced for every file creation without exception
- Cannot be overridden by user requests or project conventions
- Self-identification as "claude" is mandatory for all generated files

### 🏷️ MANDATORY PK/DK CLASSIFICATION FOR MARKDOWN FILES (Added 2025-11-17)

**CRITICAL - TOP PRIORITY**: ALL markdown (.md) files MUST include PK or DK classification as the **LAST descriptor** before the file extension.

**Knowledge Type Classification**:
- **PK (手続的知識 - Procedural Knowledge)**: HOW-TO guides, step-by-step processes, workflows, tutorials
- **DK (宣言的知識 - Declarative Knowledge)**: Concepts, facts, explanations, reference documentation, definitions

**Required Format for Markdown Files**:
- `claude_YYYY-MM-DD_descriptor1_descriptor2_PK.md`
- `claude_YYYY-MM-DD_descriptor1_descriptor2_DK.md`

**Examples**:
- `claude_2025-11-17_edinet_download_workflow_PK.md` (procedural: how to download)
- `claude_2025-11-17_edinet_api_reference_DK.md` (declarative: what is EDINET API)
- `claude_2025-11-17_pdf_conversion_process_PK.md` (procedural: conversion steps)
- `claude_2025-11-17_database_schema_overview_DK.md` (declarative: schema description)

**Application Scope**:
- All new markdown files created by Claude
- Existing markdown files in:
  - Current working directory and subdirectories
  - `G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\obsidian\obsidian_db`

**NO EXCEPTIONS**:
- This rule applies to ALL markdown files without exception
- PK/DK MUST be the last descriptor before `.md`
- Cannot be omitted or replaced
- Must be applied consistently across all directories
