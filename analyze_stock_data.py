import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Excelファイルのパス
file_path = r"G:\Dropbox\JPR_共有作業\0010_FactSet_StockPrice_Analysis\D_20190228_FactSet_StockPrice_Download_10years_2025-08-13_v01.xlsb"

# xlsbファイルを読み込む
print("Excelファイルを読み込んでいます...")
xls = pd.ExcelFile(file_path, engine='pyxlsb')

# シート名を確認
print(f"シート名: {xls.sheet_names}")

# 最初のいくつかのシートを確認
for sheet_name in xls.sheet_names[:5]:
    print(f"\n=== シート: {sheet_name} ===")
    df = pd.read_excel(xls, sheet_name=sheet_name, nrows=10)
    print(f"データ形状: {df.shape}")
    print(f"列名: {list(df.columns)[:10]}")
    print(df.head(3))