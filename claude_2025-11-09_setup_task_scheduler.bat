@echo off
REM Windowsタスクスケジューラに自動リマインダーを設定
REM 管理者権限で実行してください

echo ========================================
echo NOTE投稿リマインダー - タスクスケジューラ設定
echo ========================================
echo.
echo このスクリプトは以下のタスクを作成します:
echo - 毎日朝8:00にリマインダーチェック
echo - 投稿日の前日と当日に通知
echo.
pause

REM 現在のディレクトリを取得
set CURRENT_DIR=%~dp0
set BATCH_FILE=%CURRENT_DIR%claude_2025-11-09_note_posting_reminder.bat

echo.
echo バッチファイル: %BATCH_FILE%
echo.

REM タスクスケジューラにタスクを作成
schtasks /create /tn "NOTE投稿リマインダー" /tr "\"%BATCH_FILE%\"" /sc daily /st 08:00 /f

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ タスクスケジューラに登録完了！
    echo.
    echo 毎日朝8:00に自動チェックされます
    echo.
    echo 確認方法:
    echo 1. タスクスケジューラを開く
    echo 2. 「NOTE投稿リマインダー」を探す
    echo.
) else (
    echo.
    echo ❌ エラー: タスクの作成に失敗しました
    echo.
    echo 原因: 管理者権限が必要です
    echo.
    echo 解決方法:
    echo 1. このバッチファイルを右クリック
    echo 2. 「管理者として実行」を選択
    echo.
)

pause
