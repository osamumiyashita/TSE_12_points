#!/usr/bin/env python3
"""
企業価値創造のためのタスク重要度評価システム（デモ版）
58社の上場企業に対して主要タスクの重要度を評価
"""

import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
from pathlib import Path

# 出力ディレクトリ作成
OUTPUT_DIR = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\task_value_analysis"
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=== 企業価値創造タスク重要度評価システム（デモ版） ===")
print(f"実行時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# デモ用タスクリスト（実際は約1,500タスク）
demo_tasks = [
    {'category': 'ST', 'name': '経営戦略策定'},
    {'category': 'ST', 'name': 'IT戦略企画'},
    {'category': 'ST', 'name': 'DX推進戦略'},
    {'category': 'ST', 'name': '新規事業企画'},
    {'category': 'PL', 'name': '事業計画策定'},
    {'category': 'PL', 'name': 'プロジェクト計画'},
    {'category': 'PL', 'name': 'リソース計画'},
    {'category': 'DV', 'name': 'システム開発'},
    {'category': 'DV', 'name': 'アプリケーション開発'},
    {'category': 'DV', 'name': 'AI/機械学習開発'},
    {'category': 'OP', 'name': 'システム運用'},
    {'category': 'OP', 'name': 'インフラ運用'},
    {'category': 'OP', 'name': 'サービスデスク運用'},
    {'category': 'MG', 'name': 'プロジェクト管理'},
    {'category': 'MG', 'name': 'リスク管理'},
    {'category': 'MG', 'name': '品質管理'},
    {'category': 'MG', 'name': 'セキュリティ管理'},
    {'category': 'MG', 'name': 'コンプライアンス管理'},
    {'category': 'MG', 'name': 'データガバナンス'},
    {'category': 'MG', 'name': '資産管理'}
]

# デモ用企業リスト（実際は58社）
demo_companies = [
    {'code': '4307', 'name': '野村総合研究所', 'text': 'ITソリューション、コンサルティング、成長戦略、DX推進'},
    {'code': '9613', 'name': 'NTTデータ', 'text': 'システムインテグレーション、デジタル変革、グローバル展開'},
    {'code': '4704', 'name': 'トレンドマイクロ', 'text': 'セキュリティソフトウェア、サイバーセキュリティ、リスク管理'},
    {'code': '3626', 'name': 'TIS', 'text': 'ITサービス、クラウド、AI活用、業務効率化'},
    {'code': '4684', 'name': 'オービック', 'text': 'ERPシステム、業務効率化、コスト削減、収益性向上'}
]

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
    score = category_scores.get(task_category, base_score)
    
    # 企業特性による調整
    if company_text:
        text_lower = company_text.lower()
        
        # 売上高成長への貢献
        if any(word in text_lower for word in ['成長', 'growth', '拡大', '新規']):
            if any(word in task_name for word in ['戦略', '企画', 'DX']):
                score += 1
        
        # NOPATマージン改善への貢献
        if any(word in text_lower for word in ['効率', 'コスト', '収益性']):
            if any(word in task_name for word in ['管理', '最適化', '効率']):
                score += 1
        
        # IC/S削減への貢献
        if any(word in text_lower for word in ['資産', '投資', 'クラウド']):
            if any(word in task_name for word in ['資産管理', 'クラウド', 'インフラ']):
                score += 1
        
        # WACC低減への貢献
        if any(word in text_lower for word in ['リスク', 'セキュリティ', 'ガバナンス']):
            if any(word in task_name for word in ['リスク', 'セキュリティ', 'コンプライアンス']):
                score += 1
    
    # スコアを10-20の範囲に収める
    return max(10, min(20, score))

# メイン処理
print("\n[Step 1] タスク重要度評価実行中...")
all_results = {}

for company in demo_companies:
    print(f"\n企業: {company['code']} {company['name']}")
    
    # 各タスクを評価
    task_scores = []
    for task in demo_tasks:
        score = evaluate_task_importance(company['text'], task['name'], task['category'])
        
        # 貢献理由を生成
        if score >= 18:
            reason = '経営戦略に直接貢献し、企業価値創造率を大幅に向上'
        elif score >= 16:
            reason = '業務効率化によりNOPATマージン改善に貢献'
        elif score >= 14:
            reason = '運用最適化によりIC/S削減に寄与'
        else:
            reason = 'リスク管理強化によりWACC低減を支援'
        
        task_scores.append({
            'category': task['category'],
            'name': task['name'],
            'score': score,
            'reason': reason
        })
    
    # スコアでソート（降順）
    task_scores.sort(key=lambda x: x['score'], reverse=True)
    all_results[company['code']] = task_scores
    
    # 企業別レポート作成
    output_file = os.path.join(OUTPUT_DIR, f"company_{company['code']}_demo.md")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"# 企業価値創造タスク重要度分析: {company['code']} {company['name']}\n\n")
        f.write(f"分析日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # トップタスク
        f.write("## Task Importance Ratings (Top 10)\n\n")
        f.write("| 中分類タスク | スケール (10-20) | 企業価値創造への貢献理由 |\n")
        f.write("|--------------|------------------|------------------------|\n")
        
        for task in task_scores[:10]:
            f.write(f"| {task['name']} | {task['score']} | {task['reason']} |\n")
        
        # 戦略的推奨事項
        f.write("\n## Strategic Recommendations\n\n")
        
        # スコア分布分析
        high_score_tasks = [t for t in task_scores if t['score'] >= 18]
        medium_score_tasks = [t for t in task_scores if 15 <= t['score'] < 18]
        
        f.write(f"1. **価値創造の最重要領域**: {len(high_score_tasks)}個の高スコアタスクに集中投資\n")
        f.write(f"2. **効率化の機会**: {len(medium_score_tasks)}個の中スコアタスクでプロセス改善\n")
        f.write("3. **リスク管理**: ガバナンス関連タスクの継続的強化\n")
    
    print(f"完了: {output_file}")

# 統合レポート作成
print("\n[Step 2] 統合分析レポート作成中...")
summary_file = os.path.join(OUTPUT_DIR, "00_demo_summary.md")

with open(summary_file, 'w', encoding='utf-8') as f:
    f.write("# タスク重要度分析サマリー（デモ版）\n\n")
    f.write(f"分析完了: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    f.write(f"- 分析企業数: {len(demo_companies)}社\n")
    f.write(f"- 評価タスク数: {len(demo_tasks)}タスク\n\n")
    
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
            'count': len(scores)
        })
    
    avg_scores.sort(key=lambda x: x['avg_score'], reverse=True)
    
    f.write("## 全企業平均での最重要タスク\n\n")
    f.write("| タスク名 | 平均スコア | 評価企業数 |\n")
    f.write("|---------|-----------|----------|\n")
    
    for task in avg_scores[:10]:
        f.write(f"| {task['name']} | {task['avg_score']:.1f} | {task['count']} |\n")
    
    f.write("\n## 業界横断的インサイト\n\n")
    f.write("1. **デジタル変革**: IT戦略・DX推進関連タスクが全業界で高評価\n")
    f.write("2. **リスク管理**: セキュリティ・コンプライアンス関連タスクの重要性上昇\n")
    f.write("3. **効率化圧力**: 管理系タスクでの自動化・最適化への注目度向上\n")

print(f"\n統合レポート作成完了: {summary_file}")
print(f"\n=== デモ版処理完了 ===")
print(f"出力先: {OUTPUT_DIR}")
print(f"企業別レポート: {len(all_results)}件")
print(f"実行時間: {datetime.now().strftime('%H:%M:%S')}")
print("\n※これはデモ版です。実際のシステムでは58社×約1,500タスクを評価します。")