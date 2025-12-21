# タスク重要度評価システム - 企業価値創造への貢献分析（全タスク版）

## 実行環境設定

```python
#!/usr/bin/env python3
import pandas as pd
import numpy as np
import os
import json
from datetime import datetime

# データパス定義
COMPANY_DATA_PATH = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\EDINET\industry\download\all\max_min\excel\max_min_analysis_2025-07-28_v001.xlsx"
TASK_DEFINITION_PATH = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\iCD協会\タスク中分類一覧＿モデル_20250715.xlsx"
OUTPUT_PATH = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\task_value_analysis"

# 出力ディレクトリ作成
os.makedirs(OUTPUT_PATH, exist_ok=True)
```

## タスク定義の読み込みと評価実行

```python
def load_all_tasks():
    """約1,500のタスク中分類を読み込み"""
    try:
        # C215:I1544のデータを読み込み
        df_tasks = pd.read_excel(
            TASK_DEFINITION_PATH, 
            sheet_name='中分類',
            skiprows=214,  # C215から開始（0-indexed）
            nrows=1330,    # I1544まで
            usecols='C:I'  # C列からI列まで
        )
        
        print(f"タスク数: {len(df_tasks)}")
        
        # タスク一覧を作成（大分類と中分類の組み合わせ）
        task_list = []
        for idx, row in df_tasks.iterrows():
            task_major = str(row.iloc[0]) if pd.notna(row.iloc[0]) else ""
            task_minor = str(row.iloc[1]) if pd.notna(row.iloc[1]) else ""
            
            if task_major and task_minor:
                task_full_name = f"{task_major}_{task_minor}"
                task_list.append({
                    'id': f"TASK_{idx:04d}",
                    'major': task_major,
                    'minor': task_minor,
                    'full_name': task_full_name
                })
        
        return task_list
        
    except Exception as e:
        print(f"タスク定義読み込みエラー: {e}")
        return []

def evaluate_task_importance(task, company_info):
    """
    個別タスクの企業価値創造への貢献度を評価
    企業価値創造式: 売上高×(NOPATマージン - IC/S×WACC)
    """
    
    # デフォルトスコア
    base_score = 14
    
    # タスクと企業情報のマッチング分析
    task_keywords = {
        '戦略': {'weight': 3, 'impact': ['売上高', 'NOPATマージン']},
        'IT': {'weight': 2, 'impact': ['NOPATマージン', 'IC/S']},
        'システム': {'weight': 2, 'impact': ['IC/S', 'NOPATマージン']},
        'デザイン': {'weight': 1, 'impact': ['売上高']},
        '要件定義': {'weight': 2, 'impact': ['IC/S', 'WACC']},
        '企画': {'weight': 2, 'impact': ['売上高', 'NOPATマージン']},
        '開発': {'weight': 2, 'impact': ['IC/S']},
        '運用': {'weight': 1, 'impact': ['WACC']},
        '保守': {'weight': 1, 'impact': ['WACC']},
        'セキュリティ': {'weight': 2, 'impact': ['WACC']},
        'ガバナンス': {'weight': 2, 'impact': ['WACC']},
        'リスク': {'weight': 2, 'impact': ['WACC']},
        'データ': {'weight': 2, 'impact': ['NOPATマージン']},
        'AI': {'weight': 3, 'impact': ['NOPATマージン', 'IC/S']},
        'DX': {'weight': 3, 'impact': ['売上高', 'NOPATマージン', 'IC/S']},
        '顧客': {'weight': 2, 'impact': ['売上高']},
        'マーケット': {'weight': 2, 'impact': ['売上高']},
        '品質': {'weight': 1, 'impact': ['NOPATマージン', 'WACC']},
        'コスト': {'weight': 2, 'impact': ['NOPATマージン', 'IC/S']},
        'イノベーション': {'weight': 3, 'impact': ['売上高', 'NOPATマージン']}
    }
    
    # 企業特性による調整
    company_keywords = {
        '製造': ['システム', '品質', 'コスト', '運用'],
        'サービス': ['顧客', 'デザイン', 'IT', 'DX'],
        '金融': ['リスク', 'ガバナンス', 'セキュリティ', 'データ'],
        'IT企業': ['開発', 'AI', 'DX', 'イノベーション'],
        '小売': ['顧客', 'マーケット', 'データ', 'システム']
    }
    
    # タスク名からキーワードマッチング
    score_adjustment = 0
    impact_reasons = []
    
    for keyword, config in task_keywords.items():
        if keyword in task['full_name']:
            score_adjustment += config['weight']
            impact_reasons.extend(config['impact'])
    
    # 企業特性とのマッチング
    for industry, preferred_keywords in company_keywords.items():
        if industry in company_info:
            for keyword in preferred_keywords:
                if keyword in task['full_name']:
                    score_adjustment += 1
    
    # 最終スコア計算（10-20の範囲に収める）
    final_score = min(20, max(10, base_score + score_adjustment))
    
    # 貢献理由の生成
    unique_impacts = list(set(impact_reasons))
    if not unique_impacts:
        unique_impacts = ['業務効率化']
    
    reason = f"{'、'.join(unique_impacts)}への貢献により企業価値創造に寄与"
    
    return {
        'score': final_score,
        'reason': reason
    }

def analyze_company_all_tasks(company_code, company_text, all_tasks):
    """企業に対して全タスクを評価"""
    
    # 企業情報の抽出
    import re
    
    company_info = ""
    
    # 業種判定
    if "製造" in company_text or "工場" in company_text:
        company_info += "製造"
    elif "金融" in company_text or "銀行" in company_text:
        company_info += "金融"
    elif "情報" in company_text or "ソフトウェア" in company_text:
        company_info += "IT企業"
    elif "小売" in company_text or "販売" in company_text:
        company_info += "小売"
    else:
        company_info += "サービス"
    
    # 全タスクの評価
    task_evaluations = []
    
    for task in all_tasks:
        evaluation = evaluate_task_importance(task, company_info)
        task_evaluations.append({
            'task_id': task['id'],
            'task_name': task['full_name'],
            'score': evaluation['score'],
            'reason': evaluation['reason']
        })
    
    return task_evaluations

# メイン実行
def main():
    print(f"実行開始: {datetime.now()}")
    print(f"出力先: {OUTPUT_PATH}")
    
    # タスク定義の読み込み
    print("\nタスク定義を読み込み中...")
    all_tasks = load_all_tasks()
    if not all_tasks:
        print("タスク定義の読み込みに失敗しました")
        return
    
    print(f"読み込み完了: {len(all_tasks)}タスク")
    
    # 企業データ読み込み
    try:
        df_companies = pd.read_excel(COMPANY_DATA_PATH, sheet_name='textblock (2)', nrows=58)
        print(f"\n企業データ読み込み完了: {len(df_companies)}社")
    except Exception as e:
        print(f"企業データ読み込みエラー: {e}")
        return
    
    # 各企業の分析
    for idx in range(len(df_companies)):
        company_code = str(df_companies.iloc[idx, 0])  # A列
        company_text = str(df_companies.iloc[idx, 4])[:5000]  # E列（最大5000文字）
        
        print(f"\n分析中: 企業 {company_code} ({idx+1}/{len(df_companies)})")
        
        # 全タスクの評価
        evaluations = analyze_company_all_tasks(company_code, company_text, all_tasks)
        
        # スコアでソート（降順）
        evaluations_sorted = sorted(evaluations, key=lambda x: x['score'], reverse=True)
        
        # 結果をMarkdown形式で整形
        result = f"# 企業 {company_code} - タスク重要度評価\n\n"
        result += f"評価日時: {datetime.now():%Y年%m月%d日 %H:%M:%S}\n"
        result += f"評価タスク数: {len(evaluations)}\n\n"
        
        # トップ20タスクを表示
        result += "## Task Importance Ratings (Top 20)\n\n"
        result += "| 中分類タスク | スケール (10-20) | 企業価値創造への貢献理由 |\n"
        result += "|--------------|------------------|------------------------|\n"
        
        for eval_data in evaluations_sorted[:20]:
            # タスク名を短縮（長すぎる場合）
            task_name = eval_data['task_name']
            if len(task_name) > 30:
                task_name = task_name[:27] + "..."
            
            result += f"| {task_name} | {eval_data['score']} | {eval_data['reason']} |\n"
        
        # スコア分布の統計
        scores = [e['score'] for e in evaluations]
        result += f"\n## スコア分布統計\n\n"
        result += f"- 平均スコア: {np.mean(scores):.1f}\n"
        result += f"- 最高スコア: {np.max(scores)}\n"
        result += f"- 最低スコア: {np.min(scores)}\n"
        result += f"- 標準偏差: {np.std(scores):.2f}\n"
        result += f"- スコア18以上のタスク数: {len([s for s in scores if s >= 18])}\n"
        result += f"- スコア15以上のタスク数: {len([s for s in scores if s >= 15])}\n"
        
        # 戦略的推奨事項
        result += "\n## Strategic Recommendations\n\n"
        
        # 高スコアタスクの強化
        top_tasks = evaluations_sorted[:5]
        top_task_names = [t['task_name'].split('_')[0] for t in top_tasks]
        unique_top_categories = list(dict.fromkeys(top_task_names))[:3]
        
        result += f"1. **重点強化領域**: {', '.join(unique_top_categories)}分野のタスクが高評価。これらの強みを活かした差別化戦略の推進\n"
        
        # 改善余地のある領域
        low_score_count = len([e for e in evaluations if e['score'] <= 12])
        if low_score_count > 100:
            result += f"2. **改善機会**: {low_score_count}タスクが低評価。特にデジタル化・自動化による効率改善の余地大\n"
        else:
            result += "2. **バランス型成長**: 全体的に高評価。各領域の継続的改善と相乗効果の追求\n"
        
        # サステナビリティ視点
        esg_related_tasks = [e for e in evaluations if any(word in e['task_name'] for word in ['ガバナンス', 'リスク', '環境', '社会'])]
        avg_esg_score = np.mean([e['score'] for e in esg_related_tasks]) if esg_related_tasks else 0
        
        if avg_esg_score >= 15:
            result += "3. **ESG経営の深化**: ガバナンス・リスク管理タスクが高評価。サステナブル経営の更なる強化により長期的企業価値向上\n"
        else:
            result += "3. **ESG統合の推進**: ESG関連タスクの強化により、持続可能な成長基盤の構築と投資家評価の向上\n"
        
        # 結果保存
        output_file = os.path.join(OUTPUT_PATH, f"company_{company_code}_all_tasks_analysis.md")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
        
        # 全評価データもJSONで保存
        json_file = os.path.join(OUTPUT_PATH, f"company_{company_code}_all_tasks_scores.json")
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump({
                'company_code': company_code,
                'evaluation_date': datetime.now().isoformat(),
                'total_tasks': len(evaluations),
                'evaluations': evaluations_sorted
            }, f, ensure_ascii=False, indent=2)
        
        print(f"完了: {output_file}")
    
    print(f"\n全企業の分析完了！")
    print(f"出力先: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
```

## 実行方法

1. このMDファイルを`claude_2025-07-28_task_importance_estimation_contribution_shareholdver_values.md`として保存
2. Claude Codeで開く
3. Pythonコードブロックを実行

## 出力内容

各企業に対して：
- 約1,500タスクすべてを10-20スケールで評価
- トップ20タスクをMarkdownテーブルで表示
- スコア分布の統計情報
- 戦略的推奨事項（3つ）
- 全タスクの評価結果をJSON形式でも保存

出力ファイル：
- `company_XXXX_all_tasks_analysis.md` - 分析レポート
- `company_XXXX_all_tasks_scores.json` - 全タスクスコアデータ