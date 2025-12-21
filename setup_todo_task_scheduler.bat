@echo off
REM ============================================
REM Setup Windows Task Scheduler for TODO Generation
REM Creates scheduled tasks for automatic TODO generation
REM Created: 2025-11-27
REM ============================================

echo ============================================
echo Setting up Windows Task Scheduler for TODO Generation
echo ============================================

REM Check for administrator privileges
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ ERROR: This script requires administrator privileges
    echo Please run as Administrator
    pause
    exit /b 1
)

set TASK_NAME="Daily TODO Generation"
set TASK_PATH="G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\run_todo_generation.bat"

echo Creating scheduled task: %TASK_NAME%

REM Delete existing task if it exists (suppress error if not found)
schtasks /delete /tn %TASK_NAME% /f >nul 2>&1

REM Create new scheduled task for daily execution at 00:00
schtasks /create ^
    /tn %TASK_NAME% ^
    /tr "\"%TASK_PATH%\"" ^
    /sc daily ^
    /st 00:00 ^
    /ru SYSTEM ^
    /rl HIGHEST ^
    /f

if %errorlevel% equ 0 (
    echo ✅ Daily task created successfully (00:00 every day)
) else (
    echo ❌ Failed to create daily task
    goto :error
)

REM Create second task for missed schedule (runs at startup if computer was off)
set TASK_NAME_STARTUP="TODO Generation - Startup Check"
set PYTHON_PATH="python"
set SCRIPT_PATH="G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\claude_code_startup_check.py"

echo.
echo Creating startup task: %TASK_NAME_STARTUP%

REM Delete existing startup task if it exists
schtasks /delete /tn %TASK_NAME_STARTUP% /f >nul 2>&1

REM Create startup task
schtasks /create ^
    /tn %TASK_NAME_STARTUP% ^
    /tr "%PYTHON_PATH% \"%SCRIPT_PATH%\"" ^
    /sc onstart ^
    /delay 0001:00 ^
    /ru SYSTEM ^
    /rl HIGHEST ^
    /f

if %errorlevel% equ 0 (
    echo ✅ Startup task created successfully
) else (
    echo ❌ Failed to create startup task
    goto :error
)

REM Create task for when Claude Code starts (user logon)
set TASK_NAME_LOGON="TODO Generation - User Logon"

echo.
echo Creating logon task: %TASK_NAME_LOGON%

REM Delete existing logon task if it exists
schtasks /delete /tn %TASK_NAME_LOGON% /f >nul 2>&1

REM Create logon task
schtasks /create ^
    /tn %TASK_NAME_LOGON% ^
    /tr "%PYTHON_PATH% \"%SCRIPT_PATH%\"" ^
    /sc onlogon ^
    /ru %USERNAME% ^
    /rl HIGHEST ^
    /f

if %errorlevel% equ 0 (
    echo ✅ Logon task created successfully
) else (
    echo ❌ Failed to create logon task
    goto :error
)

echo.
echo ============================================
echo ✅ Task Scheduler Setup Complete!
echo ============================================
echo.
echo Scheduled Tasks Created:
echo 1. %TASK_NAME% - Runs daily at 00:00
echo 2. %TASK_NAME_STARTUP% - Runs at system startup
echo 3. %TASK_NAME_LOGON% - Runs at user logon
echo.
echo The system will:
echo - Generate TODO files every day at midnight
echo - Check on startup if 24+ hours have passed
echo - Check when you log in if generation is needed
echo.
echo To test immediately:
echo   schtasks /run /tn %TASK_NAME%
echo.
echo To view task status:
echo   schtasks /query /tn %TASK_NAME% /v
echo.
pause
exit /b 0

:error
echo.
echo ❌ Setup failed!
echo Please check error messages above.
echo.
pause
exit /b 1