@echo off
REM Access Holdings (7042) ETLパイプライン実行バッチファイル
REM 作成日: 2025-12-14

echo ========================================================
echo Access Holdings (7042) ETLパイプライン
echo ========================================================
echo.

REM Pythonのパスを確認
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo エラー: Pythonが見つかりません
    echo Pythonをインストールしてパスを通してください
    pause
    exit /b 1
)

echo [1/3] 前提条件チェック...
python -c "import selenium, pandas, psycopg2, chardet" 2>nul
if %errorlevel% neq 0 (
    echo.
    echo 必要なモジュールをインストール中...
    pip install selenium pandas psycopg2-binary chardet
)

echo.
echo [2/3] ETLパイプライン実行...
python run_access_holdings_etl.py

if %errorlevel% eq 0 (
    echo.
    echo ✅ ETLパイプライン正常完了
) else (
    echo.
    echo ❌ ETLパイプラインエラー
    echo ログファイルを確認してください: logs\
)

echo.
echo 処理完了しました
pause