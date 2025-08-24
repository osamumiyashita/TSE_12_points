import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Excelファイルのパス
file_path = r"G:\Dropbox\JPR_共有作業\0010_FactSet_StockPrice_Analysis\D_20190228_FactSet_StockPrice_Download_10years_2025-08-13_v01.xlsb"

print("週次リターン分析を開始します...")
print("=" * 60)

# データを読み込む
print("\nデータを読み込んでいます...")
df = pd.read_excel(file_path, sheet_name='stockprice', engine='pyxlsb')

# 企業リストを取得（25行目から34行目）
companies_info = []
for i in range(24, 34):  # 0-indexed で24から33
    code = df.iloc[i, 0]
    name = df.iloc[i, 1]
    if pd.notna(code) and pd.notna(name):
        companies_info.append({'code': code, 'name': name, 'row_index': i})

print("\n分析対象企業:")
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

# 週次リターンを計算
print("\n週次リターンを計算中...")

def calculate_weekly_returns(daily_returns, dates):
    """日次リターンから週次リターンを計算"""
    df_daily = pd.DataFrame({'return': daily_returns}, index=dates[1:])  # リターンは日数-1
    
    # 週次リサンプリング（金曜日基準）
    weekly_returns = df_daily.resample('W-FRI').sum()  # 週次リターンは日次リターンの合計
    
    return weekly_returns

# 各企業の週次相対リターンを計算
weekly_returns_dict = {}

for comp in companies_info:
    row_idx = comp['row_index']
    company_returns = []
    
    # 相対リターンデータを取得（4列目から）
    for col_idx in range(4, 4 + len(date_columns) - 1):
        try:
            value = float(df.iloc[row_idx, col_idx])
            company_returns.append(value)
        except:
            company_returns.append(np.nan)
    
    # 週次リターンに変換
    weekly_returns = calculate_weekly_returns(company_returns, date_columns)
    weekly_returns_dict[f"{comp['code']}_{comp['name']}"] = weekly_returns

# 週次データフレームに統合
weekly_returns_df = pd.DataFrame(weekly_returns_dict)

print(f"\n週次データ期間: {weekly_returns_df.index[0]} から {weekly_returns_df.index[-1]}")
print(f"週次データ数: {len(weekly_returns_df)}")

# 災害イベントデータを読み込む
disasters_df = pd.read_csv('disaster_events.csv')
disasters_df['date'] = pd.to_datetime(disasters_df['date'])

print(f"\n災害イベント数: {len(disasters_df)}")

# 週次ベースでの災害影響分析
def analyze_weekly_impact(weekly_returns_df, event_date, before_weeks=2, after_weeks=8):
    """災害前後の週次累積リターンを計算"""
    results = {}
    
    # イベント週を特定
    event_week = pd.Timestamp(event_date) + pd.Timedelta(days=(4 - pd.Timestamp(event_date).weekday()))  # 金曜日に調整
    
    # 前後の期間を設定
    start_week = event_week - timedelta(weeks=before_weeks)
    end_week = event_week + timedelta(weeks=after_weeks)
    
    for company in weekly_returns_df.columns:
        # 該当期間のデータを取得
        mask = (weekly_returns_df.index >= start_week) & (weekly_returns_df.index <= end_week)
        period_returns = weekly_returns_df.loc[mask, company]
        
        if len(period_returns) > 0:
            # イベント週を基準に分割
            event_idx = None
            for i, date in enumerate(period_returns.index):
                if date >= event_week:
                    event_idx = i
                    break
            
            if event_idx is not None:
                # イベント後の累積リターン（1, 2, 4, 8週後）
                post_returns = {}
                for weeks in [1, 2, 4, 8]:
                    if event_idx + weeks <= len(period_returns):
                        # 累積リターンを計算
                        cum_return = period_returns.iloc[event_idx:event_idx+weeks].sum()
                        post_returns[f'week_{weeks}'] = cum_return
                
                # イベント前の累積リターン（-2, -1週）
                for weeks in [-2, -1]:
                    if event_idx + weeks >= 0:
                        cum_return = period_returns.iloc[event_idx+weeks:event_idx].sum()
                        post_returns[f'week_{weeks}'] = cum_return
                
                results[company] = post_returns
    
    return results

# 全災害イベントの週次影響を分析
print("\n災害イベントの週次影響を分析中...")
all_weekly_impacts = []

for _, disaster in disasters_df.iterrows():
    event_date = disaster['date']
    event_type = disaster['type']
    event_name = disaster['name']
    
    # 週次データの期間内のイベントのみ分析
    if event_date >= weekly_returns_df.index[0] - timedelta(weeks=2) and \
       event_date <= weekly_returns_df.index[-1] - timedelta(weeks=8):
        impacts = analyze_weekly_impact(weekly_returns_df, event_date)
        
        for company, returns in impacts.items():
            for period, return_value in returns.items():
                all_weekly_impacts.append({
                    'event_date': event_date,
                    'event_type': event_type,
                    'event_name': event_name,
                    'company': company,
                    'period': period,
                    'return': return_value
                })

# DataFrameに変換
weekly_impacts_df = pd.DataFrame(all_weekly_impacts)

# 企業名を整理
company_names_map = {
    'nan_日特建設': '日特建設',
    'nan_ライト工業': 'ライト工業',
    'nan_不動テトラ': '不動テトラ',
    'nan_ショーボンドホールディングス': 'ショーボンドHD',
    'nan_応用地質': '応用地質',
    'nan_前田工繊': '前田工繊',
    'nan_日本基礎技術': '日本基礎技術',
    'nan_技研製作所': '技研製作所',
    'nan_川崎地質': '川崎地質',
    'nan_nan': 'その他'
}

weekly_impacts_df['company_clean'] = weekly_impacts_df['company'].map(lambda x: company_names_map.get(x, x))

# 週次分析結果のサマリー
print("\n===== 週次分析結果サマリー =====")

# 災害タイプ別・期間別の平均週次リターン
for event_type in ['地震', '台風', '豪雨']:
    print(f"\n【{event_type}イベント - 週次累積リターン】")
    
    type_impacts = weekly_impacts_df[weekly_impacts_df['event_type'] == event_type]
    
    if len(type_impacts) > 0:
        # 期間ごとの平均を計算
        for period in ['week_1', 'week_2', 'week_4', 'week_8']:
            period_data = type_impacts[type_impacts['period'] == period]
            
            if len(period_data) > 0:
                print(f"\n  {period.replace('week_', '')}週後:")
                company_means = period_data.groupby('company_clean')['return'].agg(['mean', 'std', 'count'])
                company_means = company_means.sort_values('mean', ascending=False)
                
                for company, row in company_means.head(5).iterrows():
                    if company != 'その他':
                        print(f"    {company:15s}: {row['mean']:7.3f}% (σ={row['std']:6.3f}, n={int(row['count'])})")

# データを保存
weekly_impacts_df.to_csv('weekly_disaster_impacts.csv', index=False, encoding='utf-8-sig')
print("\n週次影響データを weekly_disaster_impacts.csv に保存しました")

# 週次サマリー統計を作成
weekly_summary_stats = []

for company in weekly_impacts_df['company_clean'].unique():
    if company and company != 'その他':
        company_data = weekly_impacts_df[weekly_impacts_df['company_clean'] == company]
        
        for event_type in ['地震', '台風', '豪雨']:
            type_data = company_data[company_data['event_type'] == event_type]
            
            for period in ['week_1', 'week_2', 'week_4', 'week_8']:
                period_data = type_data[type_data['period'] == period]
                
                if len(period_data) > 0:
                    weekly_summary_stats.append({
                        'company': company,
                        'event_type': event_type,
                        'period': period,
                        'mean_return': period_data['return'].mean(),
                        'std_return': period_data['return'].std(),
                        'median_return': period_data['return'].median(),
                        'count': len(period_data),
                        'max_return': period_data['return'].max(),
                        'min_return': period_data['return'].min(),
                        'positive_ratio': (period_data['return'] > 0).mean()
                    })

weekly_summary_df = pd.DataFrame(weekly_summary_stats)
weekly_summary_df.to_csv('weekly_disaster_summary.csv', index=False, encoding='utf-8-sig')
print("週次サマリー統計を weekly_disaster_summary.csv に保存しました")

# ボラティリティ分析
print("\n===== 週次ボラティリティ分析 =====")

volatility_analysis = []

for company in weekly_impacts_df['company_clean'].unique():
    if company and company != 'その他':
        company_data = weekly_impacts_df[weekly_impacts_df['company_clean'] == company]
        
        # 災害前後のボラティリティ比較
        pre_event = company_data[company_data['period'].isin(['week_-2', 'week_-1'])]
        post_event = company_data[company_data['period'].isin(['week_1', 'week_2'])]
        
        if len(pre_event) > 0 and len(post_event) > 0:
            pre_vol = pre_event['return'].std()
            post_vol = post_event['return'].std()
            vol_change = (post_vol - pre_vol) / pre_vol * 100 if pre_vol > 0 else 0
            
            volatility_analysis.append({
                'company': company,
                'pre_event_volatility': pre_vol,
                'post_event_volatility': post_vol,
                'volatility_change_%': vol_change
            })

volatility_df = pd.DataFrame(volatility_analysis)
volatility_df = volatility_df.sort_values('volatility_change_%')

print("\nボラティリティ変化（災害前後）:")
for _, row in volatility_df.iterrows():
    print(f"  {row['company']:15s}: {row['volatility_change_%']:6.1f}% "
          f"(前:{row['pre_event_volatility']:.3f} → 後:{row['post_event_volatility']:.3f})")

volatility_df.to_csv('weekly_volatility_analysis.csv', index=False, encoding='utf-8-sig')
print("\nボラティリティ分析を weekly_volatility_analysis.csv に保存しました")