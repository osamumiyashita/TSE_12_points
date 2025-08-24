import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Excelファイルのパス
file_path = r"G:\Dropbox\JPR_共有作業\0010_FactSet_StockPrice_Analysis\D_20190228_FactSet_StockPrice_Download_10years_2025-08-13_v01.xlsb"

print("データを読み込んでいます...")
df = pd.read_excel(file_path, sheet_name='stockprice', engine='pyxlsb')

# 企業リストを取得（25行目から34行目）
companies_info = []
for i in range(24, 34):  # 0-indexed で24から33
    code = df.iloc[i, 0]
    name = df.iloc[i, 1]
    companies_info.append({'code': code, 'name': name, 'row_index': i})

print("分析対象企業:")
for comp in companies_info:
    print(f"  {comp['code']}: {comp['name']}")

# 日付列を取得（3列目以降）
date_columns = []
date_strings = []
for col_idx in range(2, df.shape[1]):
    date_str = df.columns[col_idx]
    try:
        date = pd.to_datetime(date_str, format='%m/%d/%Y')
        date_columns.append(date)
        date_strings.append(date_str)
    except:
        break

print(f"\nデータ期間: {date_columns[0]} から {date_columns[-1]}")
print(f"データ日数: {len(date_columns)}")

# 相対リターンデータを取得（E25からCP34 = 行24-33、列4以降）
# ただし、列番号を再確認
# E列 = 5列目（0-indexedで4）から始まる相対リターンデータ
returns_data = {}

for comp in companies_info:
    row_idx = comp['row_index']
    company_returns = []
    
    # 相対リターンデータは4列目（0-indexed）から
    for col_idx in range(4, 4 + len(date_columns) - 1):  # リターンは日数-1
        try:
            value = float(df.iloc[row_idx, col_idx])
            company_returns.append(value)
        except:
            company_returns.append(np.nan)
    
    returns_data[f"{comp['code']}_{comp['name']}"] = company_returns

# DataFrameに変換（日付は1日ずらす - リターンは翌日のもの）
returns_df = pd.DataFrame(returns_data, index=date_columns[1:])

# 災害イベントデータを読み込む
disasters_df = pd.read_csv('disaster_events.csv')
disasters_df['date'] = pd.to_datetime(disasters_df['date'])

print(f"\n災害イベント数: {len(disasters_df)}")

# 災害前後のパフォーマンスを分析
def analyze_event_impact(returns_df, event_date, before_days=5, after_days=20):
    """災害前後の累積リターンを計算"""
    results = {}
    
    # イベント前後の日付範囲
    start_date = event_date - timedelta(days=before_days)
    end_date = event_date + timedelta(days=after_days)
    
    for company in returns_df.columns:
        # 該当期間のデータを取得
        mask = (returns_df.index >= start_date) & (returns_df.index <= end_date)
        period_returns = returns_df.loc[mask, company]
        
        if len(period_returns) > 0:
            # イベント前後で分割
            event_idx = None
            for i, date in enumerate(period_returns.index):
                if date >= event_date:
                    event_idx = i
                    break
            
            if event_idx is not None:
                # イベント後の累積リターン（1, 3, 5, 10, 20日後）
                post_returns = {}
                for days in [1, 3, 5, 10, 20]:
                    if event_idx + days <= len(period_returns):
                        # 累積リターンを計算
                        cum_return = period_returns.iloc[event_idx:event_idx+days].sum()
                        post_returns[f'day_{days}'] = cum_return
                
                results[company] = post_returns
    
    return results

# 全災害イベントの影響を分析
all_impacts = []

for _, disaster in disasters_df.iterrows():
    event_date = disaster['date']
    event_type = disaster['type']
    event_name = disaster['name']
    
    # リターンデータの期間内のイベントのみ分析
    if event_date >= returns_df.index[0] and event_date <= returns_df.index[-1]:
        impacts = analyze_event_impact(returns_df, event_date)
        
        for company, returns in impacts.items():
            for period, return_value in returns.items():
                all_impacts.append({
                    'event_date': event_date,
                    'event_type': event_type,
                    'event_name': event_name,
                    'company': company,
                    'period': period,
                    'return': return_value
                })

# DataFrameに変換
impacts_df = pd.DataFrame(all_impacts)

# 企業別・期間別の平均リターンを計算
print("\n===== 災害後の平均累積相対リターン（%） =====")

# 災害タイプ別の分析
for event_type in ['地震', '台風', '豪雨']:
    print(f"\n【{event_type}イベント】")
    type_impacts = impacts_df[impacts_df['event_type'] == event_type]
    
    if len(type_impacts) > 0:
        # 各企業の各期間の平均リターン
        pivot_table = type_impacts.pivot_table(
            values='return',
            index='company',
            columns='period',
            aggfunc='mean'
        )
        
        # 並び替え（5日後リターンで降順）
        if 'day_5' in pivot_table.columns:
            pivot_table = pivot_table.sort_values('day_5', ascending=False)
        
        print(pivot_table.round(3))

# 全体統計を保存
impacts_df.to_csv('disaster_impacts_raw.csv', index=False, encoding='utf-8-sig')
print("\n詳細データを disaster_impacts_raw.csv に保存しました")

# サマリー統計を作成
summary_stats = []

for company in returns_df.columns:
    company_data = impacts_df[impacts_df['company'] == company]
    
    for event_type in ['地震', '台風', '豪雨']:
        type_data = company_data[company_data['event_type'] == event_type]
        
        for period in ['day_1', 'day_3', 'day_5', 'day_10', 'day_20']:
            period_data = type_data[type_data['period'] == period]
            
            if len(period_data) > 0:
                summary_stats.append({
                    'company': company,
                    'event_type': event_type,
                    'period': period,
                    'mean_return': period_data['return'].mean(),
                    'std_return': period_data['return'].std(),
                    'count': len(period_data),
                    'max_return': period_data['return'].max(),
                    'min_return': period_data['return'].min()
                })

summary_df = pd.DataFrame(summary_stats)
summary_df.to_csv('disaster_impact_summary.csv', index=False, encoding='utf-8-sig')
print("サマリー統計を disaster_impact_summary.csv に保存しました")