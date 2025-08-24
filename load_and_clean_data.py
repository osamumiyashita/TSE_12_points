import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Excelファイルのパス
file_path = r"G:\Dropbox\JPR_共有作業\0010_FactSet_StockPrice_Analysis\D_20190228_FactSet_StockPrice_Download_10years_2025-08-13_v01.xlsb"

# データを読み込む
print("データを読み込んでいます...")
df = pd.read_excel(file_path, sheet_name='stockprice', engine='pyxlsb')

# データ構造を詳しく確認
print(f"\nデータ形状: {df.shape}")
print(f"\n最初の2列（企業情報）:")
print(df.iloc[:, :2])

# 日付列を確認（3列目以降）
print(f"\n日付列（サンプル）:")
date_cols = df.columns[2:12]
print(date_cols.tolist())

# 企業一覧を取得
companies = df.iloc[1:, 0:2]  # 最初の行はヘッダー情報なので除外
companies.columns = ['Code', 'Name']
print(f"\n企業一覧:")
for idx, row in companies.iterrows():
    print(f"{row['Code']}: {row['Name']}")

# 日付をdatetime形式に変換
date_columns = []
for col in df.columns[2:]:
    try:
        # 日付文字列をdatetimeに変換
        date_columns.append(pd.to_datetime(col, format='%m/%d/%Y'))
    except:
        break

print(f"\n有効な日付列数: {len(date_columns)}")
print(f"期間: {date_columns[0]} から {date_columns[-1]}")

# TOPIXデータと各企業の株価データを分離
topix_data = df.iloc[0, 2:2+len(date_columns)].values.astype(float)
print(f"\nTOPIXデータ数: {len(topix_data)}")

# 各企業の相対リターンを計算
print("\n各企業の相対リターンを計算中...")
relative_returns = {}

for idx, row in companies.iterrows():
    company_code = row['Code']
    company_name = row['Name']
    
    # 企業の株価データを取得
    stock_prices = df.iloc[idx, 2:2+len(date_columns)].values.astype(float)
    
    # 日次リターンを計算
    stock_returns = np.diff(stock_prices) / stock_prices[:-1] * 100
    topix_returns = np.diff(topix_data) / topix_data[:-1] * 100
    
    # 相対リターン（企業リターン - TOPIXリターン）
    relative_return = stock_returns - topix_returns
    
    relative_returns[f"{company_code}_{company_name}"] = relative_return
    
    print(f"{company_code} {company_name}: 平均相対リターン = {np.mean(relative_return):.4f}%")

# データフレームに変換して保存
returns_df = pd.DataFrame(relative_returns, index=date_columns[1:])
returns_df.to_csv('relative_returns.csv')
print("\n相対リターンデータを relative_returns.csv に保存しました")

# 企業リストも保存
companies.to_csv('companies_list.csv', index=False)
print("企業リストを companies_list.csv に保存しました")