# Version History Management

## Quick Commands

### Check Version History
```bash
# Show recent 10 versions
python check_version.py list

# Show recent 20 versions
python check_version.py list 20
```

### View Version Details
```bash
# Show details for version 1
python check_version.py show 1
```

### Restore to Previous Version
```bash
# Show restore instructions for version 1
python check_version.py restore 1
```

## Database Location

Version history is stored in: `data/version_history.duckdb`

## Tables

### version_history
- `version_id`: Unique version identifier
- `version_tag`: Version tag (e.g., v1.4.0)
- `commit_hash`: Git commit hash
- `commit_timestamp`: Commit timestamp
- `commit_message`: Full commit message
- `files_changed`: Number of files changed
- `insertions`: Lines added
- `deletions`: Lines removed

### file_changes
- `change_id`: Unique change identifier
- `version_id`: Reference to version
- `file_path`: Path to changed file
- `change_type`: 'created', 'modified', or 'deleted'
- `lines_added`: Lines added in this file
- `lines_removed`: Lines removed in this file

## Current Version

**Version:** v1.4.0  
**Commit:** a3829cec  
**Timestamp:** 2025-12-01T03:50:03+09:00  
**Changes:** 15 files, +1315 -60

### Key Features
- Complete UI implementation per UI_GUIDELINES.md
- Universal MD specifications compliance
- X1 card added at cols[0]
- X13 3-layer stacked composition
- Fixed chart text positioning and fonts
- Database SQL query fixes

## Adding New Versions

To add a new version after making changes:

```bash
# 1. Make your changes
# 2. Commit to git
git add -A
git commit -m "Your commit message"

# 3. Add to version history database
python version_history.py
```

## Restoring to Previous Version

```bash
# 1. Check version history
python check_version.py list

# 2. Get restore instructions
python check_version.py restore <version_id>

# 3. Follow the instructions shown
```
