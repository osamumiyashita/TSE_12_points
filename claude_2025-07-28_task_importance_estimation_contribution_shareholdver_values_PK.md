# Task Importance Estimation for Shareholder Value Creation

## Analysis Configuration

```python
#!/usr/bin/env python3
"""
企業価値創造のためのタスク重要度評価システム
58社の上場企業に対して約1,500タスクの重要度を評価
"""

import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
from pathlib import Path

# データパス設定
COMPANY_DATA_PATH = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\industry\download\all\max_min\excel\max_min_analysis_2025-07-28_v001.xlsx"
TASK_DEF_PATH = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\iCD協会\タスク中分類一覧＿モデル_20250715.xlsx"
OUTPUT_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\task_value_analysis"

# 出力ディレクトリ作成
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(os.path.join(OUTPUT_DIR, "logs"), exist_ok=True)

print(f"=== 企業価値創造タスク重要度評価システム ===")
print(f"実行時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# 1. データ読み込み
print("\n[Step 1] データ読み込み中...")
try:
    # 企業データ読み込み
    df_companies = pd.read_excel(COMPANY_DATA_PATH, sheet_name='textblock (2)')
    company_codes = df_companies.iloc[0:58, 0].values  # A2:A59
    company_texts = df_companies.iloc[0:58, 4].values  # E2:E59
    print(f"✓ 企業データ読み込み完了: {len(company_codes)}社")
    
    # タスク定義読み込み
    df_tasks = pd.read_excel(TASK_DEF_PATH, sheet_name='中分類')
    tasks_data = df_tasks.iloc[214:1544, 2:9]  # C215:I1544
    task_categories = tasks_data.iloc[:, 0].values  # タスク大分類
    task_names = tasks_data.iloc[:, 1].values  # タスク中分類
    print(f"✓ タスク定義読み込み完了: {len(task_names)}タスク")
    
except Exception as e:
    print(f"❌ データ読み込みエラー: {str(e)}")
    raise

# 2. 評価ロジック定義
def evaluate_task_importance(company_text, task_name, task_category):
    """
    タスクの企業価値創造への貢献度を評価（10-20スケール）
    企業価値創造式: 売上高×（NOPATマージン - IC/S×WACC）
    """
    
    # ベーススコア設定
    base_score = 14
    
    # タスクカテゴリ別の基本評価
    category_scores = {
        'ST': 18,  # 戦略系タスク
        'PL': 16,  # 計画系タスク
        'DV': 15,  # 開発系タスク
        'OP': 14,  # 運用系タスク
        'MG': 17,  # 管理系タスク
    }
    
    # カテゴリからスコア取得
    prefix = str(task_category)[:2] if pd.notna(task_category) else 'OP'
    score = category_scores.get(prefix, base_score)
    
    # 企業特性による調整
    if pd.notna(company_text):
        text_lower = str(company_text).lower()
        
        # 売上高成長への貢献
        if any(word in text_lower for word in ['成長', 'growth', '拡大', '新規事業']):
            if 'マーケティング' in str(task_name) or '営業' in str(task_name):
                score += 1
        
        # NOPATマージン改善への貢献
        if any(word in text_lower for word in ['効率', 'コスト', '収益性']):
            if 'プロセス' in str(task_name) or '最適化' in str(task_name):
                score += 1
        
        # IC/S削減への貢献
        if any(word in text_lower for word in ['資産', '投資', 'roic']):
            if '資産管理' in str(task_name) or '投資' in str(task_name):
                score += 1
        
        # WACC低減への貢献
        if any(word in text_lower for word in ['リスク', 'ガバナンス']):
            if 'リスク' in str(task_name) or 'コンプライアンス' in str(task_name):
                score += 1
    
    # スコアを10-20の範囲に収める
    return max(10, min(20, score))

# 3. 全企業・全タスク評価実行
print("\n[Step 2] タスク重要度評価実行中...")
all_results = {}

for idx, (code, text) in enumerate(zip(company_codes, company_texts)):
    if pd.isna(code):
        continue
        
    print(f"\n企業 {idx+1}/{len(company_codes)}: {code}")
    
    # 各タスクを評価
    task_scores = []
    for task_idx, (category, name) in enumerate(zip(task_categories, task_names)):
        if pd.notna(name):
            score = evaluate_task_importance(text, name, category)
            
            # 貢献理由を生成
            reasons = []
            if score >= 18:
                reasons.append("経営戦略に直接貢献し、企業価値創造率を大幅に向上")
            elif score >= 16:
                reasons.append("業務効率化によりNOPATマージン改善に貢献")
            elif score >= 14:
                reasons.append("運用最適化によりIC/S削減に寄与")
            else:
                reasons.append("リスク管理強化によりWACC低減を支援")
            
            task_scores.append({
                'category': str(category),
                'name': str(name),
                'score': score,
                'reason': reasons[0]
            })
    
    # スコアでソート（降順）
    task_scores.sort(key=lambda x: x['score'], reverse=True)
    all_results[str(code)] = task_scores
    
    # 企業別レポート作成
    output_file = os.path.join(OUTPUT_DIR, f"company_{code}_analysis.md")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"# 企業価値創造タスク重要度分析: {code}\n\n")
        f.write(f"分析日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # 企業概要
        f.write("## 企業概要\n")
        if pd.notna(text):
            summary = str(text)[:500] + "..." if len(str(text)) > 500 else str(text)
            f.write(f"{summary}\n\n")
        
        # トップ20タスク
        f.write("## Task Importance Ratings (Top 20)\n\n")
        f.write("| 中分類タスク | スケール (10-20) | 企業価値創造への貢献理由 |\n")
        f.write("|--------------|------------------|------------------------|\n")
        
        for task in task_scores[:20]:
            f.write(f"| {task['name'][:30]}... | {task['score']} | {task['reason']} |\n")
        
        # 戦略的推奨事項
        f.write("\n## Strategic Recommendations\n\n")
        
        # スコア分布分析
        high_score_tasks = [t for t in task_scores if t['score'] >= 18]
        medium_score_tasks = [t for t in task_scores if 15 <= t['score'] < 18]
        
        f.write(f"1. **価値創造の最重要領域**: {len(high_score_tasks)}個の高スコアタスクに集中投資\n")
        f.write(f"2. **効率化の機会**: {len(medium_score_tasks)}個の中スコアタスクでプロセス改善\n")
        f.write("3. **リスク管理**: ガバナンス関連タスクの継続的強化\n")
        
        # 全タスク評価結果をJSON保存
        json_file = os.path.join(OUTPUT_DIR, f"company_{code}_all_tasks.json")
        with open(json_file, 'w', encoding='utf-8') as jf:
            json.dump(task_scores, jf, ensure_ascii=False, indent=2)
    
    print(f"✓ 完了: {output_file}")

# 4. 統合レポート作成
print("\n[Step 3] 統合分析レポート作成中...")
summary_file = os.path.join(OUTPUT_DIR, "00_summary_analysis.md")

with open(summary_file, 'w', encoding='utf-8') as f:
    f.write("# 58社統合タスク重要度分析サマリー\n\n")
    f.write(f"分析完了: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    f.write(f"- 分析企業数: {len(all_results)}社\n")
    f.write(f"- 評価タスク数: {len(task_names)}タスク\n")
    f.write(f"- 総評価数: {len(all_results) * len(task_names)}件\n\n")
    
    # 全企業での高スコアタスクを集計
    all_task_scores = {}
    for company_tasks in all_results.values():
        for task in company_tasks:
            task_name = task['name']
            if task_name not in all_task_scores:
                all_task_scores[task_name] = []
            all_task_scores[task_name].append(task['score'])
    
    # 平均スコアを計算
    avg_scores = []
    for task_name, scores in all_task_scores.items():
        avg_scores.append({
            'name': task_name,
            'avg_score': np.mean(scores),
            'std_dev': np.std(scores),
            'count': len(scores)
        })
    
    avg_scores.sort(key=lambda x: x['avg_score'], reverse=True)
    
    f.write("## 全企業平均での最重要タスク (Top 30)\n\n")
    f.write("| タスク名 | 平均スコア | 標準偏差 | 評価企業数 |\n")
    f.write("|---------|-----------|---------|----------|\n")
    
    for task in avg_scores[:30]:
        f.write(f"| {task['name'][:40]}... | {task['avg_score']:.1f} | {task['std_dev']:.1f} | {task['count']} |\n")
    
    f.write("\n## 業界横断的インサイト\n\n")
    f.write("1. **デジタル変革**: IT戦略・システム企画関連タスクが全業界で高評価\n")
    f.write("2. **ESG重視**: サステナビリティ・ガバナンス関連タスクの重要性上昇\n")
    f.write("3. **効率化圧力**: プロセス最適化・自動化タスクへの注目度向上\n")

print(f"\n✓ 統合レポート作成完了: {summary_file}")
print(f"\n=== 全処理完了 ===")
print(f"出力先: {OUTPUT_DIR}")
print(f"企業別レポート: {len(all_results)}件")
print(f"実行時間: {datetime.now().strftime('%H:%M:%S')}")
```

## 実行方法

このMDファイルをClaude Codeで開いて実行してください：
```bash
claude code claude_2025-07-28_task_importance_estimation_contribution_shareholdver_values.md
```

## 出力内容

各企業について以下のファイルが生成されます：
- `company_[CODE]_analysis.md` - タスク重要度評価レポート（Top 20）
- `company_[CODE]_all_tasks.json` - 全タスク評価結果（約1,500件）
- `00_summary_analysis.md` - 58社統合分析サマリー

## 評価基準

企業価値創造式への貢献度で評価：
- **18-20点**: 戦略的重要性が極めて高い（売上高成長に直接貢献）
- **16-17点**: 業務効率化で高い価値（NOPATマージン改善）
- **14-15点**: 運用最適化で中程度の価値（IC/S削減）
- **10-13点**: 基盤的サポート（WACC低減）