@echo off
REM EDINET Incremental Import - Windows Batch File
REM Run this whenever you have new ZIP files to import
REM Created: 2025-10-26

echo ========================================
echo EDINET Incremental Import
echo ========================================
echo.

cd /d "%~dp0"

python claude_2025-10-26_incremental_import.py

echo.
pause
