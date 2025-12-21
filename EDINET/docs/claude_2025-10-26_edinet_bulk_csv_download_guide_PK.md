# 📊 EDINET 有価証券報告書 CSV一括ダウンロードシステム

## 🎯 目的
EDINETから全上場企業の最新有価証券報告書をCSV形式（ZIP圧縮）で一括ダウンロードし、体系的に保存するシステム

## 📁 保存先ディレクトリ
```
G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip\
```

## 📝 ファイル命名規則
```
{証券コード}_{企業名}_{年度}_有価証券報告書.zip

例：
1929_日特建設_2024_有価証券報告書.zip
7203_トヨタ自動車_2024_有価証券報告書.zip
```

## 🚀 実行手順

### Step 1: EDINETコードリストの取得

#### 1.1 コードリスト取得スクリプト
```python
import requests
import pandas as pd
import json
from datetime import datetime
import os

def get_edinet_code_list():
    """
    EDINETコードリストを取得
    """
    # EDINETコードリストAPI
    url = "https://disclosure2.edinet-fsa.go.jp/api/v2/documents/codelist"

    response = requests.get(url)

    if response.status_code == 200:
        # CSVとして保存
        csv_path = "edinet_code_list.csv"
        with open(csv_path, 'wb') as f:
            f.write(response.content)

        # DataFrameとして読み込み
        df = pd.read_csv(csv_path, encoding='cp932')

        # 上場企業のみフィルタリング（証券コードが存在する企業）
        listed_companies = df[df['証券コード'].notna()].copy()

        # 必要な列のみ抽出
        listed_companies = listed_companies[[
            'EDINETコード',
            '証券コード',
            '提出者名',
            '提出者名（英字）',
            '提出者法人番号'
        ]]

        # 証券コードを文字列として整形（4桁）
        listed_companies['証券コード'] = listed_companies['証券コード'].apply(
            lambda x: str(int(x)).zfill(4) if pd.notna(x) else ''
        )

        return listed_companies
    else:
        raise Exception(f"Failed to get code list: {response.status_code}")

# 実行
code_list = get_edinet_code_list()
print(f"取得した上場企業数: {len(code_list)}")
code_list.to_csv("listed_companies.csv", index=False, encoding='utf-8-sig')
```

### Step 2: 最新有価証券報告書の検索

#### 2.1 各企業の最新有報を検索
```python
import time
from typing import Dict, List, Optional

def search_latest_yuho(edinet_code: str, company_name: str, max_days: int = 365) -> Optional[Dict]:
    """
    特定企業の最新有価証券報告書を検索

    Parameters:
    - edinet_code: EDINETコード
    - company_name: 企業名（ログ用）
    - max_days: 遡る最大日数

    Returns:
    - 最新の有報情報（docID, 提出日, 期末日など）
    """
    base_url = "https://disclosure2.edinet-fsa.go.jp/api/v2/documents.json"

    # 今日から遡って検索
    end_date = datetime.now()
    start_date = end_date - pd.Timedelta(days=max_days)

    # 日付範囲を30日ごとに分割（API制限対策）
    date_ranges = []
    current = start_date
    while current < end_date:
        next_date = min(current + pd.Timedelta(days=30), end_date)
        date_ranges.append((current, next_date))
        current = next_date

    latest_doc = None

    for date_start, date_end in reversed(date_ranges):  # 新しい日付から検索
        params = {
            'date': date_start.strftime('%Y-%m-%d'),
            'type': 2,  # 有価証券報告書
            'Edinet_Code': edinet_code
        }

        try:
            response = requests.get(base_url, params=params)
            if response.status_code == 200:
                data = response.json()

                if data['metadata']['resultset']['count'] > 0:
                    # 有価証券報告書（ordinanceCode: 010, formCode: 030000）をフィルタ
                    for doc in data['results']:
                        if (doc['ordinanceCode'] == '010' and
                            doc['formCode'] == '030000' and
                            doc['docTypeCode'] == '120'):  # 120: 有価証券報告書

                            if latest_doc is None or doc['submitDateTime'] > latest_doc['submitDateTime']:
                                latest_doc = doc
                                latest_doc['company_name'] = company_name

            time.sleep(0.5)  # API負荷軽減

        except Exception as e:
            print(f"Error searching {company_name}: {e}")
            continue

    return latest_doc

def search_all_latest_yuho(code_list: pd.DataFrame) -> pd.DataFrame:
    """
    全企業の最新有価証券報告書を検索
    """
    results = []
    total = len(code_list)

    for idx, row in code_list.iterrows():
        print(f"検索中 [{idx+1}/{total}]: {row['提出者名']}")

        doc_info = search_latest_yuho(
            row['EDINETコード'],
            row['提出者名']
        )

        if doc_info:
            results.append({
                '証券コード': row['証券コード'],
                'EDINETコード': row['EDINETコード'],
                '企業名': row['提出者名'],
                'docID': doc_info['docID'],
                '提出日': doc_info['submitDateTime'],
                '期末日': doc_info.get('periodEnd', ''),
                '書類タイトル': doc_info['docDescription']
            })

    return pd.DataFrame(results)

# 実行
latest_docs = search_all_latest_yuho(code_list)
latest_docs.to_csv("latest_yuho_list.csv", index=False, encoding='utf-8-sig')
print(f"最新有報を発見: {len(latest_docs)}社")
```

### Step 3: CSV ZIPファイルのダウンロード

#### 3.1 ダウンロード実行スクリプト
```python
import zipfile
import shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

class EDINETCSVDownloader:
    def __init__(self, api_key: str = None):
        """
        Parameters:
        - api_key: EDINET APIキー（オプション）
        """
        self.api_key = api_key
        self.base_url = "https://disclosure2.edinet-fsa.go.jp/api/v2/documents"
        self.download_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip")
        self.download_dir.mkdir(parents=True, exist_ok=True)

    def download_csv_zip(self, doc_id: str, security_code: str, company_name: str, year: str) -> bool:
        """
        CSV形式のZIPファイルをダウンロード

        Parameters:
        - doc_id: ドキュメントID
        - security_code: 証券コード
        - company_name: 企業名
        - year: 年度

        Returns:
        - 成功: True, 失敗: False
        """
        # ファイル名を生成（禁止文字を除去）
        safe_company_name = "".join(c for c in company_name if c not in r'<>:"/\|?*')
        filename = f"{security_code}_{safe_company_name}_{year}_有価証券報告書.zip"
        filepath = self.download_dir / filename

        # 既存ファイルチェック
        if filepath.exists():
            print(f"  ✓ 既存: {filename}")
            return True

        # CSV形式（type=5）を優先、なければXBRL（type=1）
        for doc_type in [5, 1]:  # 5: CSV, 1: XBRL
            url = f"{self.base_url}/{doc_id}"
            params = {'type': doc_type}

            if self.api_key:
                params['Subscription-Key'] = self.api_key

            try:
                response = requests.get(url, params=params, stream=True)

                # Content-Typeチェック
                content_type = response.headers.get('Content-Type', '')
                if 'application/zip' in content_type or response.status_code == 200:
                    # 一時ファイルに保存
                    temp_path = filepath.with_suffix('.tmp')
                    with open(temp_path, 'wb') as f:
                        shutil.copyfileobj(response.raw, f)

                    # ZIPファイル検証
                    try:
                        with zipfile.ZipFile(temp_path, 'r') as zf:
                            # ZIPが正常か確認
                            test = zf.testzip()
                            if test is None:
                                # 正式ファイルに移動
                                temp_path.rename(filepath)
                                print(f"  ✓ ダウンロード完了: {filename} (Type={doc_type})")
                                return True
                    except:
                        temp_path.unlink(missing_ok=True)
                        continue

            except Exception as e:
                print(f"  ✗ エラー: {company_name} - {e}")
                continue

            time.sleep(0.5)  # API負荷軽減

        print(f"  ✗ 失敗: {company_name}")
        return False

    def download_all(self, doc_list: pd.DataFrame, max_workers: int = 3):
        """
        全企業のCSV ZIPファイルを並列ダウンロード

        Parameters:
        - doc_list: ドキュメント情報のDataFrame
        - max_workers: 並列数
        """
        total = len(doc_list)
        success = 0
        failed = []

        print(f"\n📥 ダウンロード開始: {total}社")
        print(f"保存先: {self.download_dir}\n")

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {}

            for idx, row in doc_list.iterrows():
                # 年度を期末日から抽出
                year = row['期末日'][:4] if pd.notna(row['期末日']) else 'unknown'

                future = executor.submit(
                    self.download_csv_zip,
                    row['docID'],
                    row['証券コード'],
                    row['企業名'],
                    year
                )
                futures[future] = row

            for future in as_completed(futures):
                row = futures[future]
                print(f"[{len([f for f in futures if f.done()])}/{total}] {row['企業名']}")

                if future.result():
                    success += 1
                else:
                    failed.append(row['企業名'])

        # 結果サマリー
        print("\n" + "="*60)
        print(f"📊 ダウンロード完了")
        print(f"  成功: {success}社")
        print(f"  失敗: {len(failed)}社")

        if failed:
            print(f"\n失敗した企業:")
            for company in failed[:10]:  # 最初の10社のみ表示
                print(f"  - {company}")
            if len(failed) > 10:
                print(f"  ... 他 {len(failed)-10}社")

        return success, failed

# 実行
downloader = EDINETCSVDownloader()
success_count, failed_list = downloader.download_all(latest_docs)
```

### Step 4: ダウンロード状況の確認

#### 4.1 ダウンロード統計レポート
```python
def generate_download_report():
    """
    ダウンロード状況のレポートを生成
    """
    download_dir = Path(r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\edinet_downloads\zip")

    # ダウンロード済みファイルの集計
    zip_files = list(download_dir.glob("*.zip"))

    # ファイル情報を収集
    file_info = []
    for zip_file in zip_files:
        parts = zip_file.stem.split('_')
        if len(parts) >= 4:
            file_info.append({
                '証券コード': parts[0],
                '企業名': parts[1],
                '年度': parts[2],
                'ファイルサイズ(MB)': zip_file.stat().st_size / (1024*1024),
                'ファイル名': zip_file.name
            })

    df_report = pd.DataFrame(file_info)

    # 統計情報
    print("📊 ダウンロード統計")
    print(f"  総ファイル数: {len(df_report)}")
    print(f"  総容量: {df_report['ファイルサイズ(MB)'].sum():.1f} MB")
    print(f"  平均サイズ: {df_report['ファイルサイズ(MB)'].mean():.1f} MB")

    # 年度別集計
    year_stats = df_report.groupby('年度').size().sort_index(ascending=False)
    print(f"\n📅 年度別ファイル数:")
    for year, count in year_stats.head(5).items():
        print(f"  {year}: {count}社")

    # レポートCSV保存
    report_path = download_dir / f"download_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df_report.to_csv(report_path, index=False, encoding='utf-8-sig')
    print(f"\n💾 レポート保存: {report_path}")

    return df_report

# 実行
report = generate_download_report()
```

## 🔧 実装の最適化ポイント

### 1. エラーハンドリング
```python
class RobustDownloader(EDINETCSVDownloader):
    def __init__(self, api_key: str = None, retry_count: int = 3):
        super().__init__(api_key)
        self.retry_count = retry_count
        self.failed_log = []

    def download_with_retry(self, doc_id: str, security_code: str,
                           company_name: str, year: str) -> bool:
        """
        リトライ機能付きダウンロード
        """
        for attempt in range(self.retry_count):
            try:
                if self.download_csv_zip(doc_id, security_code, company_name, year):
                    return True
                time.sleep(2 ** attempt)  # 指数バックオフ
            except Exception as e:
                self.failed_log.append({
                    '企業名': company_name,
                    'エラー': str(e),
                    '試行回数': attempt + 1
                })
        return False
```

### 2. 増分ダウンロード
```python
def incremental_download(code_list: pd.DataFrame, existing_files: set):
    """
    既存ファイルをスキップして増分ダウンロード
    """
    # 既存ファイルから証券コードを抽出
    downloaded_codes = {f.split('_')[0] for f in existing_files}

    # 未ダウンロードの企業のみフィルタ
    pending = code_list[~code_list['証券コード'].isin(downloaded_codes)]

    print(f"📊 増分ダウンロード")
    print(f"  既存: {len(downloaded_codes)}社")
    print(f"  新規: {len(pending)}社")

    return pending
```

### 3. データ品質チェック
```python
def validate_zip_contents(zip_path: Path) -> dict:
    """
    ZIPファイルの内容を検証
    """
    validation = {
        'valid': False,
        'has_csv': False,
        'has_xbrl': False,
        'file_count': 0,
        'total_size': 0
    }

    try:
        with zipfile.ZipFile(zip_path, 'r') as zf:
            file_list = zf.namelist()
            validation['file_count'] = len(file_list)

            for file_name in file_list:
                if file_name.endswith('.csv'):
                    validation['has_csv'] = True
                elif file_name.endswith('.xbrl'):
                    validation['has_xbrl'] = True

                info = zf.getinfo(file_name)
                validation['total_size'] += info.file_size

            validation['valid'] = validation['has_csv'] or validation['has_xbrl']

    except Exception as e:
        validation['error'] = str(e)

    return validation
```

## 📊 実行コマンド統合スクリプト

### 完全自動実行
```python
def run_complete_pipeline():
    """
    完全な処理パイプラインを実行
    """
    print("🚀 EDINET有価証券報告書一括ダウンロード開始")
    print("="*60)

    # Step 1: コードリスト取得
    print("\n📋 Step 1: EDINETコードリスト取得")
    code_list = get_edinet_code_list()
    print(f"  ✓ {len(code_list)}社の上場企業情報を取得")

    # Step 2: 最新有報検索
    print("\n🔍 Step 2: 最新有価証券報告書の検索")
    latest_docs = search_all_latest_yuho(code_list)
    print(f"  ✓ {len(latest_docs)}社の最新有報を発見")

    # Step 3: ダウンロード実行
    print("\n📥 Step 3: CSV ZIPファイルのダウンロード")
    downloader = RobustDownloader()
    success, failed = downloader.download_all(latest_docs)

    # Step 4: レポート生成
    print("\n📊 Step 4: ダウンロードレポート生成")
    report = generate_download_report()

    print("\n✅ 処理完了！")
    return {
        'total_companies': len(code_list),
        'found_reports': len(latest_docs),
        'downloaded': success,
        'failed': len(failed)
    }

# メイン実行
if __name__ == "__main__":
    results = run_complete_pipeline()
    print(f"\n最終結果: {results}")
```

## 🛠️ トラブルシューティング

### よくある問題と解決策

1. **API制限エラー**
   - 解決: `time.sleep()`を増やす、並列数を減らす

2. **ファイル名エラー**
   - 解決: Windows禁止文字を除去する処理を追加

3. **メモリ不足**
   - 解決: バッチサイズを小さくする、chunking処理

4. **ネットワークエラー**
   - 解決: リトライ機能、タイムアウト設定

## 📝 注意事項

- EDINET APIの利用規約を遵守
- 1秒あたりのリクエスト数を制限（推奨: 1-2リクエスト/秒）
- ダウンロードは営業時間外に実行を推奨
- 定期的なバックアップを推奨

## 🔄 定期実行設定

### Windows タスクスケジューラ設定
```batch
@echo off
cd /d "G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking"
python edinet_bulk_download.py >> download_log_%date:~0,4%%date:~5,2%%date:~8,2%.txt 2>&1
```

毎週日曜日の深夜2時に自動実行するよう設定することを推奨。