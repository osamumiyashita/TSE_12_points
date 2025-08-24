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

# データ読み込み
scores_df = pd.read_csv('disaster_response_scores.csv')
summary_df = pd.read_csv('disaster_impact_summary.csv')
disasters_df = pd.read_csv('disaster_events.csv')
test_results_df = pd.read_csv('statistical_test_results.csv')
ci_df = pd.read_csv('confidence_intervals.csv')

# Excelファイル作成
wb = Workbook()

# 1. サマリーシート
ws_summary = wb.active
ws_summary.title = "分析サマリー"

# タイトル設定
ws_summary['A1'] = "災害時株価パフォーマンス分析レポート"
ws_summary['A1'].font = Font(size=20, bold=True)
ws_summary['A2'] = "日特建設と類似建設会社の災害反応性分析"
ws_summary['A2'].font = Font(size=14)
ws_summary['A3'] = f"分析期間: 2015年8月〜2025年8月"

# 主要な発見
ws_summary['A5'] = "【主要な発見】"
ws_summary['A5'].font = Font(size=14, bold=True)

key_findings = [
    "1. ショーボンドHDが総合スコアで1位（災害後の株価パフォーマンスが最も良好）",
    "2. 台風時はショーボンドHD、応用地質、ライト工業が相対的に強い",
    "3. 地震時は日本基礎技術、技研製作所が比較的安定",
    "4. 豪雨時はライト工業が最も良好なパフォーマンス",
    "5. 統計的に有意なプラスリターンを示す企業は限定的（市場効率性を示唆）"
]

for i, finding in enumerate(key_findings, start=6):
    ws_summary[f'A{i}'] = finding

# 2. ランキングシート
ws_ranking = wb.create_sheet("総合ランキング")
ws_ranking['A1'] = "災害反応総合ランキング"
ws_ranking['A1'].font = Font(size=16, bold=True)

# ヘッダー設定
headers = ['順位', '企業名', '総合スコア', '地震スコア', '台風スコア', '豪雨スコア']
for col, header in enumerate(headers, start=1):
    cell = ws_ranking.cell(row=3, column=col, value=header)
    cell.font = Font(bold=True)
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.font = Font(color="FFFFFF", bold=True)
    cell.alignment = Alignment(horizontal="center")

# データ入力
scores_df_sorted = scores_df.sort_values('total_score', ascending=False).reset_index(drop=True)
for idx, row in scores_df_sorted.iterrows():
    ws_ranking.cell(row=idx+4, column=1, value=idx+1)
    ws_ranking.cell(row=idx+4, column=2, value=row['company'])
    ws_ranking.cell(row=idx+4, column=3, value=round(row['total_score'], 2))
    ws_ranking.cell(row=idx+4, column=4, value=round(row['earthquake_score'], 2))
    ws_ranking.cell(row=idx+4, column=5, value=round(row['typhoon_score'], 2))
    ws_ranking.cell(row=idx+4, column=6, value=round(row['flood_score'], 2))

# 3. 災害タイプ別分析シート
ws_by_type = wb.create_sheet("災害タイプ別分析")
ws_by_type['A1'] = "災害タイプ別パフォーマンス分析"
ws_by_type['A1'].font = Font(size=16, bold=True)

# 地震分析
ws_by_type['A3'] = "【地震イベント】"
ws_by_type['A3'].font = Font(size=12, bold=True)

earthquake_data = test_results_df[test_results_df['event_type'] == '地震'].sort_values('mean_return', ascending=False)
headers = ['企業名', '平均リターン(%)', 'p値', '有意性']
for col, header in enumerate(headers, start=1):
    cell = ws_by_type.cell(row=4, column=col, value=header)
    cell.font = Font(bold=True)
    cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")

for idx, row in earthquake_data.iterrows():
    ws_by_type.cell(row=5+idx, column=1, value=row['company'])
    ws_by_type.cell(row=5+idx, column=2, value=round(row['mean_return'], 3))
    ws_by_type.cell(row=5+idx, column=3, value=round(row['p_value'], 4))
    sig = "***" if row['significant_1%'] else ("**" if row['significant_5%'] else "-")
    ws_by_type.cell(row=5+idx, column=4, value=sig)

# 台風分析
start_row = 5 + len(earthquake_data) + 2
ws_by_type.cell(row=start_row, column=1, value="【台風イベント】").font = Font(size=12, bold=True)

typhoon_data = test_results_df[test_results_df['event_type'] == '台風'].sort_values('mean_return', ascending=False)
for col, header in enumerate(headers, start=1):
    cell = ws_by_type.cell(row=start_row+1, column=col, value=header)
    cell.font = Font(bold=True)
    cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")

for idx, row in typhoon_data.iterrows():
    ws_by_type.cell(row=start_row+2+idx, column=1, value=row['company'])
    ws_by_type.cell(row=start_row+2+idx, column=2, value=round(row['mean_return'], 3))
    ws_by_type.cell(row=start_row+2+idx, column=3, value=round(row['p_value'], 4))
    sig = "***" if row['significant_1%'] else ("**" if row['significant_5%'] else "-")
    ws_by_type.cell(row=start_row+2+idx, column=4, value=sig)

# 4. 統計分析詳細シート
ws_stats = wb.create_sheet("統計分析詳細")
ws_stats['A1'] = "統計分析詳細結果"
ws_stats['A1'].font = Font(size=16, bold=True)

ws_stats['A3'] = "【t検定結果】"
ws_stats['A3'].font = Font(size=12, bold=True)
ws_stats['A4'] = "帰無仮説: 災害後の相対リターンは0"
ws_stats['A5'] = "対立仮説: 災害後の相対リターンは0より大きい（片側検定）"

# t検定結果の表
headers = ['企業名', '災害タイプ', 'サンプル数', '平均リターン', '標準偏差', 't統計量', 'p値', '5%有意', '1%有意']
for col, header in enumerate(headers, start=1):
    cell = ws_stats.cell(row=7, column=col, value=header)
    cell.font = Font(bold=True)
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.font = Font(color="FFFFFF", bold=True)

row = 8
for _, data in test_results_df.iterrows():
    ws_stats.cell(row=row, column=1, value=data['company'])
    ws_stats.cell(row=row, column=2, value=data['event_type'])
    ws_stats.cell(row=row, column=3, value=data['n_samples'])
    ws_stats.cell(row=row, column=4, value=round(data['mean_return'], 4))
    ws_stats.cell(row=row, column=5, value=round(data['std_return'], 4))
    ws_stats.cell(row=row, column=6, value=round(data['t_statistic'], 4))
    ws_stats.cell(row=row, column=7, value=round(data['p_value'], 4))
    ws_stats.cell(row=row, column=8, value="○" if data['significant_5%'] else "")
    ws_stats.cell(row=row, column=9, value="○" if data['significant_1%'] else "")
    row += 1

# 5. 災害イベント一覧シート
ws_events = wb.create_sheet("災害イベント一覧")
ws_events['A1'] = "分析対象災害イベント一覧"
ws_events['A1'].font = Font(size=16, bold=True)

headers = ['発生日', 'タイプ', 'イベント名', '規模']
for col, header in enumerate(headers, start=1):
    cell = ws_events.cell(row=3, column=col, value=header)
    cell.font = Font(bold=True)
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.font = Font(color="FFFFFF", bold=True)

for idx, row in disasters_df.iterrows():
    ws_events.cell(row=idx+4, column=1, value=row['date'])
    ws_events.cell(row=idx+4, column=2, value=row['type'])
    ws_events.cell(row=idx+4, column=3, value=row['name'])
    ws_events.cell(row=idx+4, column=4, value=row['magnitude'])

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
output_file = "災害時株価パフォーマンス分析結果.xlsx"
wb.save(output_file)
print(f"\n分析結果を {output_file} に保存しました")

# グラフ作成（別途PNG保存）
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('災害時株価パフォーマンス分析', fontsize=16)

# 1. 総合スコアランキング
ax1 = axes[0, 0]
scores_df_sorted['company_short'] = scores_df_sorted['company'].str[:8]
ax1.barh(scores_df_sorted['company_short'], scores_df_sorted['total_score'])
ax1.set_xlabel('総合スコア')
ax1.set_title('災害反応総合ランキング')
ax1.invert_yaxis()

# 2. 災害タイプ別平均リターン
ax2 = axes[0, 1]
type_means = test_results_df.groupby('event_type')['mean_return'].mean()
ax2.bar(type_means.index, type_means.values)
ax2.set_ylabel('平均リターン(%)')
ax2.set_title('災害タイプ別平均リターン')
ax2.axhline(y=0, color='r', linestyle='--', alpha=0.3)

# 3. 企業別災害タイプスコア
ax3 = axes[1, 0]
companies = scores_df_sorted['company'][:5]
x = np.arange(len(companies))
width = 0.25

earthquake_scores = scores_df_sorted['earthquake_score'][:5]
typhoon_scores = scores_df_sorted['typhoon_score'][:5]
flood_scores = scores_df_sorted['flood_score'][:5]

ax3.bar(x - width, earthquake_scores, width, label='地震')
ax3.bar(x, typhoon_scores, width, label='台風')
ax3.bar(x + width, flood_scores, width, label='豪雨')

ax3.set_ylabel('スコア')
ax3.set_title('上位5社の災害タイプ別スコア')
ax3.set_xticks(x)
ax3.set_xticklabels([c[:8] for c in companies], rotation=45)
ax3.legend()

# 4. p値分布
ax4 = axes[1, 1]
ax4.hist(test_results_df['p_value'], bins=20, edgecolor='black')
ax4.axvline(x=0.05, color='r', linestyle='--', label='5%有意水準')
ax4.axvline(x=0.01, color='orange', linestyle='--', label='1%有意水準')
ax4.set_xlabel('p値')
ax4.set_ylabel('頻度')
ax4.set_title('統計的有意性の分布')
ax4.legend()

plt.tight_layout()
plt.savefig('災害分析グラフ.png', dpi=300, bbox_inches='tight')
print("グラフを 災害分析グラフ.png に保存しました")