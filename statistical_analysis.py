import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# 日本語表示用フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

# データ読み込み
impacts_df = pd.read_csv('disaster_impacts_raw.csv')
summary_df = pd.read_csv('disaster_impact_summary.csv')

# 企業名を整理（正式名を取得）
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

impacts_df['company_clean'] = impacts_df['company'].map(company_names_map)
summary_df['company_clean'] = summary_df['company'].map(company_names_map)

print("===== 統計学的分析結果 =====\n")

# 1. t検定による有意性検証
print("【1. 災害後リターンの統計的有意性（t検定）】")
print("帰無仮説: 災害後の相対リターンは0と有意に異ならない")
print("対立仮説: 災害後の相対リターンは0より有意に大きい（片側検定）\n")

t_test_results = []

for company in impacts_df['company_clean'].unique():
    if company and company != 'その他':
        company_data = impacts_df[impacts_df['company_clean'] == company]
        
        for event_type in ['地震', '台風', '豪雨']:
            type_data = company_data[company_data['event_type'] == event_type]
            
            # 5日後リターンで検定
            period_data = type_data[type_data['period'] == 'day_5']['return']
            
            if len(period_data) >= 3:  # 最低3サンプル必要
                # 片側t検定（リターン > 0）
                t_stat, p_value = stats.ttest_1samp(period_data, 0, alternative='greater')
                
                t_test_results.append({
                    'company': company,
                    'event_type': event_type,
                    'n_samples': len(period_data),
                    'mean_return': period_data.mean(),
                    'std_return': period_data.std(),
                    't_statistic': t_stat,
                    'p_value': p_value,
                    'significant_5%': p_value < 0.05,
                    'significant_1%': p_value < 0.01
                })

t_test_df = pd.DataFrame(t_test_results)
t_test_df = t_test_df.sort_values(['event_type', 'p_value'])

print("災害タイプ別の有意性検定結果（5日後リターン）:")
for event_type in ['地震', '台風', '豪雨']:
    print(f"\n{event_type}:")
    type_results = t_test_df[t_test_df['event_type'] == event_type]
    for _, row in type_results.iterrows():
        sig = "***" if row['significant_1%'] else ("**" if row['significant_5%'] else "")
        print(f"  {row['company']:15s}: 平均{row['mean_return']:6.3f}% (p={row['p_value']:.4f}) {sig}")

# 2. 信頼区間の計算
print("\n【2. 95%信頼区間】")
confidence_intervals = []

for company in impacts_df['company_clean'].unique():
    if company and company != 'その他':
        company_data = impacts_df[impacts_df['company_clean'] == company]
        
        for event_type in ['地震', '台風', '豪雨']:
            type_data = company_data[company_data['event_type'] == event_type]
            period_data = type_data[type_data['period'] == 'day_5']['return']
            
            if len(period_data) >= 3:
                mean = period_data.mean()
                sem = stats.sem(period_data)
                ci = stats.t.interval(0.95, len(period_data)-1, loc=mean, scale=sem)
                
                confidence_intervals.append({
                    'company': company,
                    'event_type': event_type,
                    'mean': mean,
                    'ci_lower': ci[0],
                    'ci_upper': ci[1],
                    'ci_width': ci[1] - ci[0]
                })

ci_df = pd.DataFrame(confidence_intervals)

# 3. 総合スコアリング
print("\n【3. 災害反応総合スコア】")
print("（平均リターン、有意性、安定性を総合評価）\n")

scoring_results = []

for company in impacts_df['company_clean'].unique():
    if company and company != 'その他':
        company_scores = []
        
        for event_type in ['地震', '台風', '豪雨']:
            # t検定結果
            t_result = t_test_df[(t_test_df['company'] == company) & 
                                 (t_test_df['event_type'] == event_type)]
            
            if not t_result.empty:
                mean_return = t_result.iloc[0]['mean_return']
                p_value = t_result.iloc[0]['p_value']
                std_return = t_result.iloc[0]['std_return']
                
                # スコア計算
                # 1. リターンスコア（正規化）
                return_score = mean_return * 10  # スケーリング
                
                # 2. 有意性スコア
                if p_value < 0.01:
                    sig_score = 10
                elif p_value < 0.05:
                    sig_score = 7
                elif p_value < 0.10:
                    sig_score = 4
                else:
                    sig_score = 0
                
                # 3. 安定性スコア（標準偏差の逆数）
                stability_score = min(10, 10 / (1 + std_return))
                
                # 重み付け総合スコア
                total_score = (return_score * 0.5 + sig_score * 0.3 + stability_score * 0.2)
                
                company_scores.append({
                    'event_type': event_type,
                    'score': total_score
                })
        
        if company_scores:
            avg_score = np.mean([s['score'] for s in company_scores])
            scoring_results.append({
                'company': company,
                'earthquake_score': next((s['score'] for s in company_scores if s['event_type'] == '地震'), 0),
                'typhoon_score': next((s['score'] for s in company_scores if s['event_type'] == '台風'), 0),
                'flood_score': next((s['score'] for s in company_scores if s['event_type'] == '豪雨'), 0),
                'total_score': avg_score
            })

scoring_df = pd.DataFrame(scoring_results)
scoring_df = scoring_df.sort_values('total_score', ascending=False)

print("災害反応総合ランキング:")
print("（スコアが高いほど災害時の株価パフォーマンスが良好）\n")
print(f"{'順位':<4} {'企業名':<15} {'総合スコア':<10} {'地震':<8} {'台風':<8} {'豪雨':<8}")
print("-" * 60)

for idx, row in scoring_df.iterrows():
    rank = list(scoring_df.index).index(idx) + 1
    print(f"{rank:<4} {row['company']:<15} {row['total_score']:>8.2f}   "
          f"{row['earthquake_score']:>6.2f}  {row['typhoon_score']:>6.2f}  "
          f"{row['flood_score']:>6.2f}")

# 4. 災害タイプ別ベスト企業
print("\n【4. 災害タイプ別ベスト企業】")

for event_type in ['地震', '台風', '豪雨']:
    print(f"\n{event_type}に強い企業TOP3:")
    
    type_performance = []
    for company in impacts_df['company_clean'].unique():
        if company and company != 'その他':
            company_data = impacts_df[(impacts_df['company_clean'] == company) & 
                                     (impacts_df['event_type'] == event_type)]
            period_data = company_data[company_data['period'] == 'day_5']['return']
            
            if len(period_data) >= 2:
                type_performance.append({
                    'company': company,
                    'mean_return': period_data.mean(),
                    'count': len(period_data)
                })
    
    type_df = pd.DataFrame(type_performance).sort_values('mean_return', ascending=False)
    
    for i, row in type_df.head(3).iterrows():
        print(f"  {list(type_df.index).index(i)+1}位: {row['company']} "
              f"(平均リターン: {row['mean_return']:.3f}%, n={row['count']})")

# 結果をCSVに保存
t_test_df.to_csv('statistical_test_results.csv', index=False, encoding='utf-8-sig')
ci_df.to_csv('confidence_intervals.csv', index=False, encoding='utf-8-sig')
scoring_df.to_csv('disaster_response_scores.csv', index=False, encoding='utf-8-sig')

print("\n統計分析結果を以下のファイルに保存しました:")
print("  - statistical_test_results.csv (t検定結果)")
print("  - confidence_intervals.csv (信頼区間)")
print("  - disaster_response_scores.csv (総合スコア)")