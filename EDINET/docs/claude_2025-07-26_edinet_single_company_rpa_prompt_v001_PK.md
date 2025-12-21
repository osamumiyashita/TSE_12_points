# EDINET トヨタ自動車（7203）CSV RPA自動ダウンロード - Claude CODEプロンプト
<!-- ファイル名: claude_2025-07-26_edinet_single_company_rpa_prompt_v001.md -->

## 1社のみ（トヨタ自動車）RPA実行プロンプト

```
トヨタ自動車（証券コード：7203）の有価証券報告書CSVをEDINETからRPAでダウンロードしてZIP保存するPythonスクリプトを作成してください：

【対象】
- 企業：トヨタ自動車（7203）のみ
- 文書：有価証券報告書－第121期(2024/04/01－2025/03/31)
- 形式：CSVファイルをZIPに圧縮
- ファイル名：7203_トヨタ自動車_YUHO_2025_07_26.zip
- 保存先：G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\industry\max

【実装コード】
```python
import os
import time
import asyncio
import zipfile
from datetime import datetime
from playwright.async_api import async_playwright

async def download_toyota_csv():
    """トヨタ自動車の有価証券報告書CSVをダウンロード"""
    
    # 設定値
    SECURITY_CODE = "7203"
    COMPANY_NAME = "トヨタ自動車"
    TARGET_TEXT = "有価証券報告書－第121期(2024/04/01－2025/03/31)"
    SAVE_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\industry\max"
    
    print(f"処理開始: {COMPANY_NAME}（{SECURITY_CODE}）")
    
    async with async_playwright() as p:
        # ブラウザ起動（画面表示モード）
        print("ブラウザを起動中...")
        browser = await p.chromium.launch(
            headless=False,  # 画面を表示
            slow_mo=1000     # 操作を見やすくする（1秒遅延）
        )
        
        context = await browser.new_context(
            accept_downloads=True
        )
        page = await context.new_page()
        
        try:
            # 1. EDINETトップページにアクセス
            print("EDINETにアクセス中...")
            await page.goto("https://disclosure2.edinet-fsa.go.jp/WEEK0010.aspx")
            await page.wait_for_load_state("networkidle")
            
            # 2. 証券コード入力
            print(f"証券コード {SECURITY_CODE} を入力中...")
            code_input = await page.wait_for_selector('input[name="ctl00$ContentPlaceHolder1$txtSecuritiesCode"]', timeout=10000)
            await code_input.fill(SECURITY_CODE)
            
            # 3. 検索ボタンクリック
            print("検索実行中...")
            search_button = await page.wait_for_selector('input[value="検索"]', timeout=10000)
            await search_button.click()
            await page.wait_for_load_state("networkidle")
            
            # 4. 結果から対象を探す
            print(f"「{TARGET_TEXT}」を検索中...")
            rows = await page.query_selector_all('table tr')
            found = False
            
            for row in rows:
                row_text = await row.inner_text()
                if TARGET_TEXT in row_text:
                    print("対象文書を発見！")
                    
                    # CSVリンクを探してクリック
                    csv_link = await row.query_selector('a:has-text("CSV")')
                    if csv_link:
                        print("CSVダウンロード開始...")
                        
                        # ダウンロード待機
                        async with page.expect_download() as download_info:
                            await csv_link.click()
                        download = await download_info.value
                        
                        # ダウンロード完了待機
                        download_path = await download.path()
                        original_filename = await download.suggested_filename
                        print(f"ダウンロード完了: {original_filename}")
                        
                        # 5. ZIP化して保存
                        today = datetime.now().strftime("%Y_%m_%d")
                        zip_filename = f"{SECURITY_CODE}_{COMPANY_NAME}_YUHO_{today}.zip"
                        zip_path = os.path.join(SAVE_DIR, zip_filename)
                        
                        # 保存先ディレクトリ作成
                        os.makedirs(SAVE_DIR, exist_ok=True)
                        
                        # ZIP作成
                        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                            zipf.write(download_path, original_filename)
                        
                        print(f"✅ 保存完了: {zip_path}")
                        found = True
                        break
            
            if not found:
                print("❌ エラー: 対象の有価証券報告書が見つかりませんでした")
                
        except Exception as e:
            print(f"❌ エラーが発生しました: {str(e)}")
            
        finally:
            # ブラウザを閉じる
            print("ブラウザを閉じています...")
            await browser.close()
            print("処理完了")

# 実行
if __name__ == "__main__":
    asyncio.run(download_toyota_csv())
```

【必要な準備】
1. Pythonインストール
2. pip install playwright
3. python -m playwright install chromium

【実行方法】
python edinet_toyota_download.py
```

## シンプル版（エラーチェックなし）

```
最小限のコードでトヨタ自動車のCSVをダウンロード：

import asyncio
from playwright.async_api import async_playwright
import zipfile
from datetime import datetime

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        # EDINET検索
        await page.goto("https://disclosure2.edinet-fsa.go.jp/WEEK0010.aspx")
        await page.fill('input[name*="SecuritiesCode"]', "7203")
        await page.click('input[value="検索"]')
        
        # CSV探してクリック
        await page.wait_for_timeout(3000)
        rows = await page.query_selector_all('tr')
        for row in rows:
            if "第121期(2024/04/01－2025/03/31)" in await row.inner_text():
                csv = await row.query_selector('a:has-text("CSV")')
                if csv:
                    async with page.expect_download() as d:
                        await csv.click()
                    download = await d.value
                    
                    # ZIP保存
                    path = await download.path()
                    with zipfile.ZipFile(f"7203_トヨタ自動車_YUHO_{datetime.now().strftime('%Y_%m_%d')}.zip", 'w') as z:
                        z.write(path, await download.suggested_filename)
                    break
        
        await browser.close()

asyncio.run(main())
```

<!--
備忘録：
URL: https://claude.ai/chat/8d7f65a8-5b82-4831-b704-c2659d285f8e
作成者: miyashita_osamu_jpr
元のリクエストファイル名: claude_2025-07-24_docker_python_prompt_v001.md
-->