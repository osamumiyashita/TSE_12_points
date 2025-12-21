@echo off
REM NOTE投稿リマインダー
REM このバッチファイルをタスクスケジューラに登録してください

echo ========================================
echo NOTE投稿リマインダー
echo ========================================
echo.

REM 現在の日付を取得
for /f "tokens=1-3 delims=/ " %%a in ('date /t') do (
    set TODAY=%%c-%%a-%%b
)

echo 今日の日付: %TODAY%
echo.

REM Week 1チェック（11/11）
echo [Week 1] 2025-11-11
if "%TODAY%"=="2025-11-11" (
    echo ⏰ 【本日投稿日】ストーリー1を投稿してください！
    echo    時刻: 9:00
    echo    ファイル: note\pdf_process\claude_2025-11-09_note_story1_pdf_pain_solution.md
    echo.
) else if "%TODAY%"=="2025-11-10" (
    echo 📅 明日は投稿日です（ストーリー1）
    echo    準備を確認してください
    echo.
)

REM Week 2チェック（11/18）
echo [Week 2] 2025-11-18
if "%TODAY%"=="2025-11-18" (
    echo ⏰ 【本日投稿日】ストーリー2を投稿してください！
    echo    時刻: 9:00
    echo    ファイル: note\pdf_process\claude_2025-11-09_note_story2_pdf_workflow_guide.md
    echo.
) else if "%TODAY%"=="2025-11-17" (
    echo 📅 明日は投稿日です（ストーリー2）
    echo    準備を確認してください
    echo.
)

REM Week 3チェック（11/25）
echo [Week 3] 2025-11-25
if "%TODAY%"=="2025-11-25" (
    echo ⏰ 【本日投稿日】ストーリー3を投稿してください！
    echo    時刻: 9:00
    echo    ファイル: note\pdf_process\claude_2025-11-09_note_story3_pdf_insights_lessons.md
    echo.
) else if "%TODAY%"=="2025-11-24" (
    echo 📅 明日は投稿日です（ストーリー3）
    echo    準備を確認してください
    echo.
)

echo ========================================
pause
