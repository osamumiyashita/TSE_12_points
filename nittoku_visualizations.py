#!/usr/bin/env python3
"""
日特建設 人的資本データ可視化
Nittoku Construction Human Capital Visualizations
"""

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import pandas as pd

# 日本語フォント設定
plt.rcParams['font.sans-serif'] = ['MS Gothic', 'Yu Gothic', 'Hiragino Sans', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# カラーパレット設定
colors = {
    'primary': '#1E3A8A',    # 濃紺
    'secondary': '#3B82F6',  # 青
    'accent': '#10B981',     # 緑
    'warning': '#F59E0B',    # オレンジ
    'danger': '#EF4444',     # 赤
    'gray': '#6B7280'        # グレー
}

# Figure 1: 地域別従業員分布
def plot_regional_distribution():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # データ
    regions = ['Tokyo', 'Osaka', 'Kyushu', 'Tohoku', 'Sapporo/\nHokuriku', 'Hiroshima', 'Nagoya', 'Overseas', 'Others']
    employees = [229, 169, 125, 114, 95, 90, 89, 20, 256]
    
    # 円グラフ
    ax1.pie(employees, labels=regions, autopct='%1.1f%%', startangle=90,
            colors=plt.cm.Blues_r(np.linspace(0.3, 0.9, len(regions))))
    ax1.set_title('Regional Distribution of Employees\n地域別従業員分布', fontsize=14, fontweight='bold')
    
    # 棒グラフ
    ax2.barh(regions, employees, color=colors['primary'])
    ax2.set_xlabel('Number of Employees / 従業員数', fontsize=11)
    ax2.set_title('Employee Count by Region\n地域別従業員数', fontsize=14, fontweight='bold')
    ax2.grid(axis='x', alpha=0.3)
    
    # 値を表示
    for i, v in enumerate(employees):
        ax2.text(v + 3, i, str(v), va='center')
    
    plt.tight_layout()
    return fig

# Figure 2: 資格保有状況
def plot_certifications():
    fig, ax = plt.subplots(figsize=(12, 7))
    
    certifications = [
        '1st Class Civil Eng.\n1級土木施工管理技士',
        '2nd Class Civil Eng.\n2級土木施工管理技士',
        'Surveyor\n測量士・測量士補',
        'Slope Management\n斜面施工管理技術者',
        'Landslide Prevention\n地すべり防止工事士',
        'Professional Engineer\n技術士・技術士補',
        'Foundation Specialist\n基礎施工専門技術者'
    ]
    
    holders = [648, 526, 290, 173, 114, 109, 100]
    percentages = [54.6, 44.3, 24.4, 14.6, 9.6, 9.2, 8.4]
    
    x = np.arange(len(certifications))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, holders, width, label='Number of Holders / 保有者数', color=colors['primary'])
    ax2 = ax.twinx()
    bars2 = ax2.bar(x + width/2, percentages, width, label='% of Total Employees / 全従業員比', color=colors['accent'])
    
    ax.set_xlabel('Certification Type / 資格種別', fontsize=12)
    ax.set_ylabel('Number of Holders / 保有者数', fontsize=12)
    ax2.set_ylabel('Percentage (%) / 割合 (%)', fontsize=12)
    ax.set_title('Technical Certifications Distribution\n技術資格保有状況', fontsize=16, fontweight='bold', pad=20)
    
    ax.set_xticks(x)
    ax.set_xticklabels(certifications, rotation=45, ha='right')
    
    # 凡例
    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc='upper right')
    
    # グリッド
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    return fig

# Figure 3: 年齢構成と業界比較
def plot_age_distribution():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # 日特建設の年齢構成
    age_groups = ['20s', '30s', '40s+']
    nittoku_dist = [19.7, 14.7, 65.6]
    industry_avg = [15, 25, 60]  # 業界平均（推定）
    
    x = np.arange(len(age_groups))
    width = 0.35
    
    ax1.bar(x - width/2, nittoku_dist, width, label='Nittoku / 日特建設', color=colors['primary'])
    ax1.bar(x + width/2, industry_avg, width, label='Industry Avg / 業界平均', color=colors['gray'])
    
    ax1.set_xlabel('Age Group / 年齢層', fontsize=12)
    ax1.set_ylabel('Percentage (%) / 割合 (%)', fontsize=12)
    ax1.set_title('Age Distribution Comparison\n年齢構成比較', fontsize=14, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(age_groups)
    ax1.legend()
    ax1.grid(axis='y', alpha=0.3)
    
    # 値を表示
    for i, (n, ind) in enumerate(zip(nittoku_dist, industry_avg)):
        ax1.text(i - width/2, n + 1, f'{n}%', ha='center')
        ax1.text(i + width/2, ind + 1, f'{ind}%', ha='center')
    
    # 若手比率の重要性
    labels = ['Young Talent\n若手 (20-30s)', 'Experienced\n経験者 (40s+)']
    sizes = [34.4, 65.6]
    explode = (0.1, 0)
    
    ax2.pie(sizes, explode=explode, labels=labels, autopct='%1.1f%%',
            shadow=True, startangle=90, colors=[colors['accent'], colors['primary']])
    ax2.set_title('Talent Composition\n人材構成', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    return fig

# Figure 4: KPIダッシュボード
def plot_kpi_dashboard():
    fig = plt.figure(figsize=(15, 10))
    
    # KPIデータ
    kpis = {
        'Revenue per Employee\n従業員一人当たり売上': {'value': 53.8, 'unit': 'M¥', 'target': 60, 'color': colors['primary']},
        'Technical Density\n技術者密度': {'value': 98.9, 'unit': '%', 'target': 95, 'color': colors['accent']},
        'Patent Intensity\n特許密度': {'value': 64.4, 'unit': '/100', 'target': 70, 'color': colors['secondary']},
        'Parental Leave\n育休取得率': {'value': 100, 'unit': '%', 'target': 100, 'color': colors['accent']},
        'Innovation Index\nイノベーション指数': {'value': 85, 'unit': 'pts', 'target': 90, 'color': colors['warning']},
        'ESG Score\nESGスコア': {'value': 78, 'unit': 'pts', 'target': 85, 'color': colors['primary']}
    }
    
    # 2x3のグリッドでKPIを表示
    for i, (kpi_name, kpi_data) in enumerate(kpis.items(), 1):
        ax = fig.add_subplot(2, 3, i)
        
        # ゲージチャート風の表示
        theta = np.linspace(0, np.pi, 100)
        r = 1
        
        # 背景の半円
        ax.plot(r * np.cos(theta), r * np.sin(theta), 'lightgray', linewidth=20, alpha=0.3)
        
        # 実績値の表示
        value_theta = np.pi * (1 - kpi_data['value'] / max(100, kpi_data['target'] * 1.2))
        ax.plot([0, r * np.cos(value_theta)], [0, r * np.sin(value_theta)], 
                kpi_data['color'], linewidth=5)
        
        # 数値表示
        ax.text(0, -0.3, f"{kpi_data['value']}{kpi_data['unit']}", 
                ha='center', fontsize=16, fontweight='bold')
        ax.text(0, -0.5, f"Target: {kpi_data['target']}{kpi_data['unit']}", 
                ha='center', fontsize=10, color='gray')
        
        # タイトル
        ax.set_title(kpi_name, fontsize=11, pad=10)
        
        # 軸の設定
        ax.set_xlim(-1.2, 1.2)
        ax.set_ylim(-0.6, 1.2)
        ax.set_aspect('equal')
        ax.axis('off')
    
    fig.suptitle('Human Capital KPI Dashboard\n人的資本KPIダッシュボード', 
                 fontsize=18, fontweight='bold', y=0.98)
    
    plt.tight_layout()
    return fig

# Figure 5: 投資効果シミュレーション
def plot_investment_simulation():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # 5年間の予測
    years = ['2024', '2025', '2026', '2027', '2028', '2029']
    revenue_base = [639, 650, 670, 700, 750, 800]
    revenue_with_investment = [639, 660, 700, 760, 840, 920]
    
    ax1.plot(years, revenue_base, marker='o', label='Base Case / 基本ケース', 
             color=colors['gray'], linewidth=2)
    ax1.plot(years, revenue_with_investment, marker='s', 
             label='With HC Investment / 人的資本投資あり', 
             color=colors['primary'], linewidth=3)
    
    ax1.fill_between(years, revenue_base, revenue_with_investment, 
                      alpha=0.3, color=colors['accent'])
    
    ax1.set_xlabel('Year / 年度', fontsize=12)
    ax1.set_ylabel('Revenue (Billion ¥) / 売上高（億円）', fontsize=12)
    ax1.set_title('Revenue Projection with Human Capital Investment\n人的資本投資による売上予測', 
                  fontsize=14, fontweight='bold')
    ax1.legend()
    ax1.grid(alpha=0.3)
    
    # ROI分析
    investments = ['Young Talent\n若手採用', 'Digital Training\nデジタル教育', 
                   'Knowledge Transfer\n技術継承', 'Global Expansion\nグローバル展開']
    roi_values = [250, 400, 300, 200]
    
    bars = ax2.bar(investments, roi_values, color=[colors['primary'], colors['accent'], 
                                                    colors['secondary'], colors['warning']])
    
    ax2.set_ylabel('ROI (%) / 投資収益率 (%)', fontsize=12)
    ax2.set_title('Expected ROI by Investment Area\n投資分野別期待ROI', 
                  fontsize=14, fontweight='bold')
    ax2.axhline(y=100, color='red', linestyle='--', alpha=0.5, label='Break-even / 損益分岐点')
    ax2.legend()
    ax2.grid(axis='y', alpha=0.3)
    
    # 値を表示
    for bar, value in zip(bars, roi_values):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 10, 
                f'{value}%', ha='center', fontweight='bold')
    
    plt.tight_layout()
    return fig

# メイン実行
if __name__ == "__main__":
    print("Generating Nittoku Construction Human Capital Visualizations...")
    
    # 各図を生成して保存
    figures = [
        ('regional_distribution', plot_regional_distribution()),
        ('certifications', plot_certifications()),
        ('age_distribution', plot_age_distribution()),
        ('kpi_dashboard', plot_kpi_dashboard()),
        ('investment_simulation', plot_investment_simulation())
    ]
    
    for name, fig in figures:
        filename = f'nittoku_{name}.png'
        fig.savefig(filename, dpi=150, bbox_inches='tight')
        print(f"Saved: {filename}")
    
    # すべての図を表示
    plt.show()
    
    print("\nAll visualizations generated successfully!")
    print("日特建設の人的資本分析可視化が完了しました。")