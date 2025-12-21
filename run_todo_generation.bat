@echo off
REM ============================================
REM Automated TODO Generation Script
REM Runs daily at 00:00 via Windows Task Scheduler
REM Created: 2025-11-27
REM ============================================

echo ============================================
echo TODO Generation Starting...
echo Date: %date%
echo Time: %time%
echo ============================================

REM Set the working directory
cd /d "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"

REM Log file location
set LOGFILE=todo\automated\generation_log_%date:~0,4%-%date:~5,2%-%date:~8,2%.txt

REM Create log directory if it doesn't exist
if not exist "todo\automated" mkdir "todo\automated"

REM Run the Python script and log output
echo [%date% %time%] Starting TODO generation >> "%LOGFILE%"
python automated_todo_generator.py >> "%LOGFILE%" 2>&1

REM Check if the script ran successfully
if %errorlevel% equ 0 (
    echo [%date% %time%] TODO generation completed successfully >> "%LOGFILE%"
    echo ✅ TODO files generated successfully
) else (
    echo [%date% %time%] ERROR: TODO generation failed with code %errorlevel% >> "%LOGFILE%"
    echo ❌ TODO generation failed! Check log file: %LOGFILE%
)

echo ============================================
echo TODO Generation Complete
echo Log saved to: %LOGFILE%
echo ============================================

REM Keep window open for 5 seconds if run manually
timeout /t 5 /nobreak > nul