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
company_names = ['日特建設', 'ライト工業', '不動テトラ', 'ショーボンドHD', 
                '応用地質', '前田工繊', '日本基礎技術', '技研製作所', '川崎地質', 'その他']

for i in range(24, 34):  # 0-indexed で24から33
    if i - 24 < len(company_names):
        companies_info.append({
            'code': f'{i-23}', 
            'name': company_names[i-24], 
            'row_index': i
        })

print("\n分析対象企業:")
for comp in companies_info:
    print(f"  {comp['code']}: {comp['name']}")

# 日付列を取得（3列目以降）
date_columns = []
for col_idx in range(2, df.shape[1]):
    date_str = df.columns[col_idx]
    try:
        date = pd.to_datetime(date_str, format='%m/%d/%Y')
        date_columns.append(date)
    except:
        break

print(f"\nデータ期間: {date_columns[0]} から {date_columns[-1]}")
print(f"データ日数: {len(date_columns)}")

# 日次相対リターンデータを取得
print("\n日次相対リターンデータを取得中...")
daily_returns_data = {}

for comp in companies_info:
    row_idx = comp['row_index']
    company_returns = []
    
    # 相対リターンデータは4列目（0-indexed）から
    for col_idx in range(4, min(4 + len(date_columns) - 1, df.shape[1])):
        try:
            value = float(df.iloc[row_idx, col_idx])
            company_returns.append(value / 100)  # パーセンテージを小数に変換
        except:
            company_returns.append(np.nan)
    
    # 日付インデックスを設定（リターンは日数-1）
    if len(company_returns) > 0:
        daily_returns_data[comp['name']] = pd.Series(
            company_returns[:len(date_columns)-1], 
            index=date_columns[1:len(company_returns)+1]
        )

# DataFrameに変換
daily_returns_df = pd.DataFrame(daily_returns_data)
daily_returns_df = daily_returns_df.dropna(how='all')

print(f"\n日次リターンデータ期間: {daily_returns_df.index[0]} から {daily_returns_df.index[-1]}")

# 週次リターンを計算（5営業日ごと）
print("\n週次リターンを計算中...")

# 5営業日ごとのリターンを計算
weekly_returns = []
weekly_dates = []

for i in range(0, len(daily_returns_df) - 4, 5):  # 5日ごとに移動
    week_end = daily_returns_df.index[i + 4]
    week_returns = daily_returns_df.iloc[i:i+5].sum()  # 5日間のリターンの合計
    weekly_returns.append(week_returns)
    weekly_dates.append(week_end)

weekly_returns_df = pd.DataFrame(weekly_returns, index=weekly_dates)

print(f"\n週次データ期間: {weekly_returns_df.index[0]} から {weekly_returns_df.index[-1]}")
print(f"週次データ数: {len(weekly_returns_df)}")

# 災害イベントデータを読み込む
disasters_df = pd.read_csv('disaster_events.csv')
disasters_df['date'] = pd.to_datetime(disasters_df['date'])

print(f"\n災害イベント数: {len(disasters_df)}")

# 週次ベースでの災害影響分析
def analyze_weekly_impact(weekly_df, event_date, before_weeks=2, after_weeks=8):
    """災害前後の週次累積リターンを計算"""
    results = {}
    
    # イベント日に最も近い週次データを見つける
    closest_idx = None
    min_diff = timedelta(days=999)
    
    for idx, date in enumerate(weekly_df.index):
        diff = abs(date - event_date)
        if diff < min_diff:
            min_diff = diff
            closest_idx = idx
    
    if closest_idx is None:
        return results
    
    for company in weekly_df.columns:
        company_results = {}
        
        # イベント後の累積リターン（1, 2, 4, 8週後）
        for weeks in [1, 2, 4, 8]:
            if closest_idx + weeks < len(weekly_df):
                cum_return = weekly_df.iloc[closest_idx:closest_idx+weeks][company].sum() * 100
                company_results[f'week_{weeks}'] = cum_return
        
        # イベント前の平均リターン（-2週から-1週）
        if closest_idx >= 2:
            pre_return = weekly_df.iloc[closest_idx-2:closest_idx][company].mean() * 100
            company_results['pre_event_avg'] = pre_return
        
        if company_results:
            results[company] = company_results
    
    return results

# 全災害イベントの週次影響を分析
print("\n災害イベントの週次影響を分析中...")
all_weekly_impacts = []

for _, disaster in disasters_df.iterrows():
    event_date = disaster['date']
    event_type = disaster['type']
    event_name = disaster['name']
    
    # 週次データの期間内のイベントのみ分析
    if event_date >= weekly_returns_df.index[0] and event_date <= weekly_returns_df.index[-1]:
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

if len(weekly_impacts_df) > 0:
    # 週次分析結果のサマリー
    print("\n===== 週次分析結果サマリー =====")
    
    # 災害タイプ別・期間別の平均週次リターン
    for event_type in ['地震', '台風', '豪雨']:
        print(f"\n【{event_type}イベント - 週次累積リターン】")
        
        type_impacts = weekly_impacts_df[weekly_impacts_df['event_type'] == event_type]
        
        if len(type_impacts) > 0:
            # 主要期間の分析
            for period in ['week_1', 'week_2', 'week_4', 'week_8']:
                period_data = type_impacts[type_impacts['period'] == period]
                
                if len(period_data) > 0:
                    print(f"\n  {period.replace('week_', '')}週後累積リターン:")
                    company_means = period_data.groupby('company')['return'].agg(['mean', 'std', 'count'])
                    company_means = company_means.sort_values('mean', ascending=False)
                    
                    for company, row in company_means.head(5).iterrows():
                        print(f"    {company:15s}: {row['mean']:7.3f}% (σ={row['std']:6.3f}, n={int(row['count'])})")
    
    # データを保存
    weekly_impacts_df.to_csv('weekly_disaster_impacts.csv', index=False, encoding='utf-8-sig')
    print("\n週次影響データを weekly_disaster_impacts.csv に保存しました")
    
    # 週次サマリー統計を作成
    weekly_summary_stats = []
    
    for company in weekly_impacts_df['company'].unique():
        company_data = weekly_impacts_df[weekly_impacts_df['company'] == company]
        
        for event_type in ['地震', '台風', '豪雨']:
            type_data = company_data[company_data['event_type'] == event_type]
            
            for period in ['week_1', 'week_2', 'week_4', 'week_8']:
                period_data = type_data[type_data['period'] == period]
                
                if len(period_data) >= 3:  # 最低3サンプル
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
                        'positive_ratio': (period_data['return'] > 0).mean(),
                        'sharpe_ratio': period_data['return'].mean() / period_data['return'].std() if period_data['return'].std() > 0 else 0
                    })
    
    if weekly_summary_stats:
        weekly_summary_df = pd.DataFrame(weekly_summary_stats)
        weekly_summary_df.to_csv('weekly_disaster_summary.csv', index=False, encoding='utf-8-sig')
        print("週次サマリー統計を weekly_disaster_summary.csv に保存しました")
        
        # 最も良好なパフォーマンスを示す企業（4週後リターン基準）
        print("\n===== 4週後累積リターンTOP企業 =====")
        
        four_week_data = weekly_summary_df[weekly_summary_df['period'] == 'week_4']
        
        for event_type in ['地震', '台風', '豪雨']:
            type_data = four_week_data[four_week_data['event_type'] == event_type]
            if len(type_data) > 0:
                type_data = type_data.sort_values('mean_return', ascending=False)
                print(f"\n{event_type}:")
                for idx, row in type_data.head(3).iterrows():
                    print(f"  {row['company']:15s}: {row['mean_return']:6.2f}% (n={int(row['count'])}, SR={row['sharpe_ratio']:.2f})")
    
    # リスク調整後リターン分析
    print("\n===== リスク調整後リターン（シャープレシオ）ランキング =====")
    
    sharpe_ranking = []
    for company in weekly_impacts_df['company'].unique():
        company_data = weekly_impacts_df[(weekly_impacts_df['company'] == company) & 
                                        (weekly_impacts_df['period'] == 'week_4')]
        if len(company_data) >= 5:  # 最低5サンプル
            mean_ret = company_data['return'].mean()
            std_ret = company_data['return'].std()
            sharpe = mean_ret / std_ret if std_ret > 0 else 0
            
            sharpe_ranking.append({
                'company': company,
                'mean_return': mean_ret,
                'volatility': std_ret,
                'sharpe_ratio': sharpe,
                'n_events': len(company_data)
            })
    
    if sharpe_ranking:
        sharpe_df = pd.DataFrame(sharpe_ranking).sort_values('sharpe_ratio', ascending=False)
        print("\n4週後リターンのシャープレシオ:")
        for idx, row in sharpe_df.head(5).iterrows():
            print(f"  {row['company']:15s}: SR={row['sharpe_ratio']:5.2f} "
                  f"(リターン={row['mean_return']:6.2f}%, ボラ={row['volatility']:5.2f}%, n={int(row['n_events'])})")
        
        sharpe_df.to_csv('weekly_sharpe_ratio_ranking.csv', index=False, encoding='utf-8-sig')
        print("\nシャープレシオランキングを weekly_sharpe_ratio_ranking.csv に保存しました")

else:
    print("\n週次影響データが不足しています。")

print("\n週次リターン分析が完了しました。")