import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

print("週次データの統計的検定を実施します...")
print("=" * 60)

# 週次影響データを読み込む
weekly_impacts_df = pd.read_csv('weekly_disaster_impacts.csv')
weekly_summary_df = pd.read_csv('weekly_disaster_summary.csv')

print("\n===== 週次リターンの統計的検定 =====")

# t検定による有意性検証
print("\n【1. t検定による有意性検証（4週後累積リターン）】")
print("帰無仮説: 災害後の週次累積リターンは0")
print("対立仮説: 災害後の週次累積リターンは0より大きい\n")

t_test_results = []

# 4週後リターンでの検定
four_week_data = weekly_impacts_df[weekly_impacts_df['period'] == 'week_4']

for company in four_week_data['company'].unique():
    company_data = four_week_data[four_week_data['company'] == company]
    
    for event_type in ['地震', '台風', '豪雨']:
        type_data = company_data[company_data['event_type'] == event_type]
        
        if len(type_data) >= 3:  # 最低3サンプル必要
            returns = type_data['return'].values
            
            # 片側t検定（リターン > 0）
            t_stat, p_value_two = stats.ttest_1samp(returns, 0)
            p_value = p_value_two / 2 if t_stat > 0 else 1 - p_value_two / 2
            
            # 95%信頼区間
            mean = returns.mean()
            sem = stats.sem(returns)
            ci = stats.t.interval(0.95, len(returns)-1, loc=mean, scale=sem)
            
            t_test_results.append({
                'company': company,
                'event_type': event_type,
                'n_samples': len(returns),
                'mean_return': mean,
                'std_return': returns.std(),
                't_statistic': t_stat,
                'p_value': p_value,
                'ci_lower': ci[0],
                'ci_upper': ci[1],
                'significant_5%': p_value < 0.05,
                'significant_10%': p_value < 0.10
            })

t_test_df = pd.DataFrame(t_test_results)

# 結果を表示
for event_type in ['地震', '台風', '豪雨']:
    print(f"\n{event_type}イベント（4週後累積リターン）:")
    type_results = t_test_df[t_test_df['event_type'] == event_type].sort_values('p_value')
    
    for _, row in type_results.head(5).iterrows():
        sig = "***" if row['significant_5%'] else ("*" if row['significant_10%'] else "")
        print(f"  {row['company']:15s}: μ={row['mean_return']:6.3f}% "
              f"(95%CI: [{row['ci_lower']:6.3f}, {row['ci_upper']:6.3f}]) "
              f"p={row['p_value']:.4f} {sig}")

# 結果を保存
t_test_df.to_csv('weekly_t_test_results.csv', index=False, encoding='utf-8-sig')
print("\n週次t検定結果を weekly_t_test_results.csv に保存しました")

# 2. 期間別の統計的有意性の推移
print("\n【2. 期間別統計的有意性の推移】")

period_significance = []

for period in ['week_1', 'week_2', 'week_4', 'week_8']:
    period_data = weekly_impacts_df[weekly_impacts_df['period'] == period]
    
    for company in period_data['company'].unique():
        company_period_data = period_data[period_data['company'] == company]
        
        if len(company_period_data) >= 5:
            returns = company_period_data['return'].values
            t_stat, p_value_two = stats.ttest_1samp(returns, 0)
            p_value = p_value_two / 2 if t_stat > 0 else 1 - p_value_two / 2
            
            period_significance.append({
                'company': company,
                'period': period,
                'mean_return': returns.mean(),
                'p_value': p_value,
                'n_samples': len(returns),
                'significant': p_value < 0.10
            })

period_sig_df = pd.DataFrame(period_significance)

# 有意性が高い企業を特定
significant_companies = period_sig_df[period_sig_df['significant']].groupby('company').size()
if len(significant_companies) > 0:
    print("\n有意性が確認された企業（p<0.10）:")
    for company, count in significant_companies.sort_values(ascending=False).items():
        print(f"  {company}: {count}期間で有意")

period_sig_df.to_csv('weekly_period_significance.csv', index=False, encoding='utf-8-sig')

# 3. ウィルコクソンの符号順位検定（ノンパラメトリック検定）
print("\n【3. ウィルコクソン符号順位検定（ノンパラメトリック）】")

wilcoxon_results = []

for company in four_week_data['company'].unique():
    company_data = four_week_data[four_week_data['company'] == company]
    
    if len(company_data) >= 6:  # ウィルコクソン検定には最低6サンプル必要
        returns = company_data['return'].values
        
        # ゼロでない値のみで検定
        non_zero_returns = returns[returns != 0]
        
        if len(non_zero_returns) >= 6:
            stat, p_value = stats.wilcoxon(non_zero_returns, alternative='greater')
            
            wilcoxon_results.append({
                'company': company,
                'median_return': np.median(returns),
                'mean_return': np.mean(returns),
                'n_samples': len(returns),
                'wilcoxon_stat': stat,
                'p_value': p_value,
                'significant': p_value < 0.05
            })

if wilcoxon_results:
    wilcoxon_df = pd.DataFrame(wilcoxon_results).sort_values('p_value')
    
    print("\nウィルコクソン検定結果（4週後リターン）:")
    for _, row in wilcoxon_df.head(5).iterrows():
        sig = "**" if row['significant'] else ""
        print(f"  {row['company']:15s}: 中央値={row['median_return']:6.3f}% "
              f"p={row['p_value']:.4f} {sig}")
    
    wilcoxon_df.to_csv('weekly_wilcoxon_test_results.csv', index=False, encoding='utf-8-sig')
    print("\nウィルコクソン検定結果を weekly_wilcoxon_test_results.csv に保存しました")

# 4. 効果サイズ（Cohen's d）の計算
print("\n【4. 効果サイズ（Cohen's d）】")

effect_sizes = []

for company in four_week_data['company'].unique():
    company_data = four_week_data[four_week_data['company'] == company]
    
    if len(company_data) >= 5:
        returns = company_data['return'].values
        mean = returns.mean()
        std = returns.std()
        
        # Cohen's d = mean / std
        cohens_d = mean / std if std > 0 else 0
        
        # 効果サイズの解釈
        if abs(cohens_d) < 0.2:
            interpretation = "なし"
        elif abs(cohens_d) < 0.5:
            interpretation = "小"
        elif abs(cohens_d) < 0.8:
            interpretation = "中"
        else:
            interpretation = "大"
        
        effect_sizes.append({
            'company': company,
            'mean_return': mean,
            'std_return': std,
            'cohens_d': cohens_d,
            'effect_size': interpretation,
            'n_samples': len(returns)
        })

if effect_sizes:
    effect_df = pd.DataFrame(effect_sizes).sort_values('cohens_d', ascending=False)
    
    print("\n効果サイズランキング（4週後リターン）:")
    for _, row in effect_df.head(10).iterrows():
        print(f"  {row['company']:15s}: d={row['cohens_d']:5.2f} ({row['effect_size']}) "
              f"μ={row['mean_return']:6.2f}%")
    
    effect_df.to_csv('weekly_effect_sizes.csv', index=False, encoding='utf-8-sig')
    print("\n効果サイズを weekly_effect_sizes.csv に保存しました")

# 5. 統計的パワー分析
print("\n【5. 統計的パワー分析】")

from scipy.stats import norm

power_analysis = []

for _, row in t_test_df.iterrows():
    if row['n_samples'] >= 3:
        # 効果サイズ
        effect_size = row['mean_return'] / row['std_return'] if row['std_return'] > 0 else 0
        
        # 統計的パワーの推定（簡易計算）
        # Power = 1 - β (Type II error)
        # 簡易的にサンプルサイズと効果サイズから推定
        z_alpha = norm.ppf(0.95)  # 片側5%
        z_beta = z_alpha - effect_size * np.sqrt(row['n_samples'])
        power = 1 - norm.cdf(z_beta)
        
        power_analysis.append({
            'company': row['company'],
            'event_type': row['event_type'],
            'n_samples': row['n_samples'],
            'effect_size': effect_size,
            'statistical_power': power,
            'adequate_power': power >= 0.80
        })

power_df = pd.DataFrame(power_analysis)

print("\n統計的パワーが十分な分析（Power ≥ 0.80）:")
adequate_power = power_df[power_df['adequate_power']]
if len(adequate_power) > 0:
    for _, row in adequate_power.iterrows():
        print(f"  {row['company']:15s} ({row['event_type']}): "
              f"Power={row['statistical_power']:.2f}, n={row['n_samples']}")
else:
    print("  十分な統計的パワーを持つ分析はありませんでした")

power_df.to_csv('weekly_power_analysis.csv', index=False, encoding='utf-8-sig')
print("\n統計的パワー分析を weekly_power_analysis.csv に保存しました")

print("\n週次統計的検定が完了しました。")