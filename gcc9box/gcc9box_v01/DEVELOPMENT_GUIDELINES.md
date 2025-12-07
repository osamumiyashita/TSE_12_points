# Development Guidelines

## Archiving Strategy

**IMPORTANT:** All archiving happens **automatically** without requiring user instruction.

To maintain a clear history of development, we follow these archiving rules:

### 1. Source Code Archiving (`old/`)
**When to archive:** Automatically before making significant changes to source code or at the end of a development session.
**Where:** `old/YYYYMMDD_Description/`
**What:** Copy `app.py`, `calculations.py`, `requirements.txt`, and other source files.
**Trigger:** Any major feature implementation, bug fix, or UI overhaul.

### 2. Documentation Archiving (`md/`)
**When to archive:** Automatically at the end of each development session.
**Where:** `md/YYYYMMDD_Description/`
**What:** Save all relevant markdown artifacts created during the session:
- `01_task_list.md` (from task.md artifact)
- `02_implementation_plan.md` (if created)
- `03_walkthrough.md` (if created)
- `04_session_summary.md` (comprehensive summary of work done)

### 3. Automatic Archiving Rules
- Archive sources to `old/` whenever significant code changes are made
- Archive documentation to `md/` at the end of each session
- Update `old/development_history.md` with each archive
- **No user instruction required** - this happens automatically

## Directory Structure
```
gcc9box_v01/
├── app.py
├── calculations.py
├── ...
├── old/
│   ├── 01_Original_Inputs_20251116/
│   ├── 02_MVP_Release_20251129/
│   ├── 03_HighFidelity_UI_20251129/
│   ├── development_history.md
│   └── ...
└── md/
    ├── 20251129_MVP_Creation/
    ├── 20251129_HighFidelity_UI/
    └── ...
```
