import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Excelファイルのパス
file_path = r"G:\Dropbox\JPR_共有作業\0010_FactSet_StockPrice_Analysis\D_20190228_FactSet_StockPrice_Download_10years_2025-08-13_v01.xlsb"

# データを読み込む
print("データを読み込んでいます...")
df = pd.read_excel(file_path, sheet_name='stockprice', engine='pyxlsb')

print(f"データ形状: {df.shape}")
print(f"\n最初の10行、10列を確認:")
print(df.iloc[:10, :10])

# 各行の最初の2列の値を確認
print(f"\n各行の最初の2列（企業コードと名前）:")
for i in range(10):
    col0 = df.iloc[i, 0]
    col1 = df.iloc[i, 1]
    print(f"行{i}: [{col0}] [{col1}]")

# E25からCP34の範囲を確認（Excelの列番号で）
# E = 5列目（0-indexed で4）、CP = 94列目（0-indexed で93）
# 25行目から34行目（0-indexed で24から33）
print(f"\nE25からCP34の範囲を確認:")
print(f"行25から34、列5から94:")
subset = df.iloc[24:34, 4:94]
print(subset.shape)
print(subset.head())