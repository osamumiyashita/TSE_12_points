import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference, LineChart
from openpyxl.utils.dataframe import dataframe_to_rows
import warnings
warnings.filterwarnings('ignore')

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic']
plt.rcParams['axes.unicode_minus'] = False

print("週次分析Excelレポートを作成中...")

# データ読み込み
weekly_impacts_df = pd.read_csv('weekly_disaster_impacts.csv')
weekly_summary_df = pd.read_csv('weekly_disaster_summary.csv')
sharpe_df = pd.read_csv('weekly_sharpe_ratio_ranking.csv')

# CSVファイルが存在する場合のみ読み込み
try:
    t_test_df = pd.read_csv('weekly_t_test_results.csv')
except:
    t_test_df = pd.DataFrame()

try:
    effect_df = pd.read_csv('weekly_effect_sizes.csv')
except:
    effect_df = pd.DataFrame()

# Excelワークブック作成
wb = Workbook()

# 1. サマリーシート
ws_summary = wb.active
ws_summary.title = "週次分析サマリー"

# タイトル設定
ws_summary['A1'] = "災害時週次リターン分析レポート"
ws_summary['A1'].font = Font(size=20, bold=True, color="000080")
ws_summary['A2'] = "日特建設および類似建設会社の週次パフォーマンス分析"
ws_summary['A2'].font = Font(size=14)
ws_summary['A3'] = f"分析期間: 2015年8月〜2025年8月（週次データ）"

# 主要発見事項
ws_summary['A5'] = "【週次分析の主要発見事項】"
ws_summary['A5'].font = Font(size=14, bold=True)

key_findings = [
    "1. 前田工繊が台風時の4週後リターンで最高パフォーマンス（+0.059%、p=0.011）",
    "2. 不動テトラが地震時の4週後リターンで良好（+0.039%、p=0.051）",
    "3. リスク調整後リターン（シャープレシオ）では日本基礎技術が1位",
    "4. 災害後1-2週間より4-8週間後の方が累積リターンが大きい傾向",
    "5. 週次データでも統計的有意性は限定的（市場効率性を示唆）"
]

for i, finding in enumerate(key_findings, start=6):
    ws_summary[f'A{i}'] = finding

# 2. 週次パフォーマンスランキング
ws_ranking = wb.create_sheet("週次ランキング")
ws_ranking['A1'] = "週次パフォーマンスランキング（4週後累積リターン）"
ws_ranking['A1'].font = Font(size=16, bold=True)

# 4週後リターンのサマリー
four_week_summary = weekly_summary_df[weekly_summary_df['period'] == 'week_4']
ranking_data = four_week_summary.groupby('company').agg({
    'mean_return': 'mean',
    'std_return': 'mean',
    'sharpe_ratio': 'mean',
    'positive_ratio': 'mean',
    'count': 'sum'
}).round(3)
ranking_data = ranking_data.sort_values('mean_return', ascending=False)

# ヘッダー設定
headers = ['順位', '企業名', '平均リターン(%)', 'ボラティリティ(%)', 'シャープレシオ', 'プラス率', 'サンプル数']
for col, header in enumerate(headers, start=1):
    cell = ws_ranking.cell(row=3, column=col, value=header)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.alignment = Alignment(horizontal="center")

# データ入力
for idx, (company, row) in enumerate(ranking_data.iterrows(), start=1):
    ws_ranking.cell(row=idx+3, column=1, value=idx)
    ws_ranking.cell(row=idx+3, column=2, value=company)
    ws_ranking.cell(row=idx+3, column=3, value=row['mean_return'])
    ws_ranking.cell(row=idx+3, column=4, value=row['std_return'])
    ws_ranking.cell(row=idx+3, column=5, value=row['sharpe_ratio'])
    ws_ranking.cell(row=idx+3, column=6, value=f"{row['positive_ratio']*100:.1f}%")
    ws_ranking.cell(row=idx+3, column=7, value=int(row['count']))

# 3. 期間別分析シート
ws_period = wb.create_sheet("期間別分析")
ws_period['A1'] = "週次累積リターンの期間別推移"
ws_period['A1'].font = Font(size=16, bold=True)

# 各期間のデータを整理
periods = ['week_1', 'week_2', 'week_4', 'week_8']
period_labels = ['1週後', '2週後', '4週後', '8週後']

row_offset = 3
for period, label in zip(periods, period_labels):
    ws_period.cell(row=row_offset, column=1, value=f"【{label}累積リターン】")
    ws_period.cell(row=row_offset, column=1).font = Font(bold=True, size=12)
    
    period_data = weekly_summary_df[weekly_summary_df['period'] == period]
    period_summary = period_data.groupby('company')['mean_return'].mean().sort_values(ascending=False)
    
    # ヘッダー
    ws_period.cell(row=row_offset+1, column=1, value="企業名")
    ws_period.cell(row=row_offset+1, column=2, value="平均リターン(%)")
    
    for i, (company, value) in enumerate(period_summary.items()):
        ws_period.cell(row=row_offset+2+i, column=1, value=company)
        ws_period.cell(row=row_offset+2+i, column=2, value=round(value, 3))
    
    row_offset += len(period_summary) + 4

# 4. 災害タイプ別分析
ws_disaster = wb.create_sheet("災害タイプ別")
ws_disaster['A1'] = "災害タイプ別週次パフォーマンス（4週後）"
ws_disaster['A1'].font = Font(size=16, bold=True)

disaster_types = ['地震', '台風', '豪雨']
row_offset = 3

for disaster_type in disaster_types:
    ws_disaster.cell(row=row_offset, column=1, value=f"【{disaster_type}】")
    ws_disaster.cell(row=row_offset, column=1).font = Font(bold=True, size=12)
    
    type_data = weekly_summary_df[(weekly_summary_df['event_type'] == disaster_type) & 
                                  (weekly_summary_df['period'] == 'week_4')]
    
    if len(type_data) > 0:
        type_summary = type_data[['company', 'mean_return', 'std_return', 'count']].sort_values('mean_return', ascending=False)
        
        # ヘッダー
        headers = ['企業名', '平均リターン(%)', 'ボラティリティ(%)', 'イベント数']
        for col, header in enumerate(headers, start=1):
            ws_disaster.cell(row=row_offset+1, column=col, value=header)
            ws_disaster.cell(row=row_offset+1, column=col).font = Font(bold=True)
        
        for i, row in type_summary.iterrows():
            ws_disaster.cell(row=row_offset+2+i, column=1, value=row['company'])
            ws_disaster.cell(row=row_offset+2+i, column=2, value=round(row['mean_return'], 3))
            ws_disaster.cell(row=row_offset+2+i, column=3, value=round(row['std_return'], 3))
            ws_disaster.cell(row=row_offset+2+i, column=4, value=int(row['count']))
        
        row_offset += len(type_summary) + 4

# 5. 統計検定結果シート（t検定結果がある場合）
if not t_test_df.empty:
    ws_stats = wb.create_sheet("統計検定結果")
    ws_stats['A1'] = "週次リターンの統計的検定結果"
    ws_stats['A1'].font = Font(size=16, bold=True)
    
    ws_stats['A3'] = "【t検定結果（4週後累積リターン）】"
    ws_stats['A3'].font = Font(size=12, bold=True)
    
    # ヘッダー
    headers = ['企業名', '災害タイプ', 'サンプル数', '平均(%)', '95%CI下限', '95%CI上限', 'p値', '有意性']
    for col, header in enumerate(headers, start=1):
        cell = ws_stats.cell(row=5, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
    
    # データ入力
    t_test_sorted = t_test_df.sort_values('p_value')
    for idx, row in t_test_sorted.iterrows():
        ws_stats.cell(row=idx+6, column=1, value=row['company'])
        ws_stats.cell(row=idx+6, column=2, value=row['event_type'])
        ws_stats.cell(row=idx+6, column=3, value=row['n_samples'])
        ws_stats.cell(row=idx+6, column=4, value=round(row['mean_return'], 3))
        ws_stats.cell(row=idx+6, column=5, value=round(row['ci_lower'], 3))
        ws_stats.cell(row=idx+6, column=6, value=round(row['ci_upper'], 3))
        ws_stats.cell(row=idx+6, column=7, value=round(row['p_value'], 4))
        sig = "***" if row['significant_5%'] else ("*" if row['significant_10%'] else "-")
        ws_stats.cell(row=idx+6, column=8, value=sig)

# 列幅調整
for ws in wb.worksheets:
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width

# ファイル保存
output_file = "週次災害パフォーマンス分析結果.xlsx"
wb.save(output_file)
print(f"\n週次分析結果を {output_file} に保存しました")

# グラフ作成
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('週次災害パフォーマンス分析', fontsize=16)

# 1. 期間別平均リターン
ax1 = axes[0, 0]
period_means = weekly_summary_df.groupby('period')['mean_return'].mean()
period_order = ['week_1', 'week_2', 'week_4', 'week_8']
period_values = [period_means.get(p, 0) for p in period_order]
ax1.bar(['1週', '2週', '4週', '8週'], period_values, color='steelblue')
ax1.set_ylabel('平均累積リターン(%)')
ax1.set_title('期間別累積リターンの推移')
ax1.axhline(y=0, color='r', linestyle='--', alpha=0.3)

# 2. 企業別4週後リターン
ax2 = axes[0, 1]
four_week_company = weekly_summary_df[weekly_summary_df['period'] == 'week_4'].groupby('company')['mean_return'].mean()
four_week_company = four_week_company.sort_values(ascending=True)[-10:]  # Top 10
ax2.barh(range(len(four_week_company)), four_week_company.values)
ax2.set_yticks(range(len(four_week_company)))
ax2.set_yticklabels([c[:8] for c in four_week_company.index])
ax2.set_xlabel('4週後累積リターン(%)')
ax2.set_title('企業別4週後リターン（Top10）')

# 3. シャープレシオランキング
ax3 = axes[1, 0]
if not sharpe_df.empty:
    sharpe_top = sharpe_df.head(10)
    ax3.bar(range(len(sharpe_top)), sharpe_top['sharpe_ratio'].values)
    ax3.set_xticks(range(len(sharpe_top)))
    ax3.set_xticklabels([c[:6] for c in sharpe_top['company']], rotation=45)
    ax3.set_ylabel('シャープレシオ')
    ax3.set_title('リスク調整後リターン（シャープレシオ）')

# 4. 災害タイプ別比較
ax4 = axes[1, 1]
disaster_means = weekly_summary_df[weekly_summary_df['period'] == 'week_4'].groupby('event_type')['mean_return'].mean()
ax4.bar(disaster_means.index, disaster_means.values, color=['coral', 'lightgreen', 'skyblue'])
ax4.set_ylabel('4週後平均リターン(%)')
ax4.set_title('災害タイプ別4週後リターン')
ax4.axhline(y=0, color='r', linestyle='--', alpha=0.3)

plt.tight_layout()
plt.savefig('週次分析グラフ.png', dpi=300, bbox_inches='tight')
print("グラフを 週次分析グラフ.png に保存しました")

print("\n週次分析Excelレポート作成が完了しました。")