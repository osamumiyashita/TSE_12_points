@echo off
echo ===============================================
echo Obsidian Workspace.json Sync Error Fix Script
echo ===============================================
echo.

echo Fixing Obsidian workspace.json sync error...
echo.

REM Navigate to script directory
cd /d "%~dp0"

REM Create minimal workspace.json with proper JSON formatting
(
echo {
echo   "main": {
echo     "id": "a31e734deaa8fc22",
echo     "type": "split",
echo     "children": [{
echo       "id": "15208e1f401fc2b1",
echo       "type": "tabs",
echo       "children": [{
echo         "id": "4a3114dbc9f20ed6",
echo         "type": "leaf",
echo         "state": {"type": "empty", "state": {}}
echo       }]
echo     }],
echo     "direction": "vertical"
echo   },
echo   "left": {
echo     "id": "4e41528fbf75a7d8",
echo     "type": "split",
echo     "children": [{
echo       "id": "9faade04c1be12b4",
echo       "type": "tabs",
echo       "children": [{
echo         "id": "a67c75e27bb59d50",
echo         "type": "leaf",
echo         "state": {
echo           "type": "file-explorer",
echo           "state": {"sortOrder": "alphabetical"}
echo         }
echo       }]
echo     }],
echo     "direction": "horizontal",
echo     "width": 300
echo   },
echo   "right": {
echo     "id": "cef2abe6eeda4060",
echo     "type": "split",
echo     "children": [],
echo     "direction": "horizontal",
echo     "width": 300,
echo     "collapsed": true
echo   },
echo   "left-ribbon": {"hiddenItems": {}},
echo   "active": "a67c75e27bb59d50",
echo   "lastOpenFiles": []
echo }
) > ".obsidian\workspace.json"

echo Workspace.json has been reset to minimal state.
echo.

REM Delete backup files
echo Cleaning up backup files...
del /Q .obsidian\workspace-MSI*.json 2>nul
del /Q .obsidian\workspace.json.backup 2>nul

echo.
echo ===============================================
echo Fix complete!
echo ===============================================
echo.
echo Please:
echo 1. Wait for OneDrive to sync (check system tray)
echo 2. Restart Obsidian if it's running
echo.
echo Press any key to exit...
pause >nul