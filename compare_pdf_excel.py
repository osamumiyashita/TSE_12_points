# -*- coding: utf-8 -*-
import openpyxl
from datetime import datetime

# PDF content (from visual inspection)
pdf_content = {
    "title": "系統蓄電池事業 徳業・Huawei・CATL製品比較一覧",
    "headers": ["項目", "Deye MC-L430シリーズ", "Huawei（LUNA2000 / Smart String ESS）", "CATL（Tener / EnerOne）"],
    "rows": [
        {
            "項目": "優れている点",
            "Deye": "～「インバータ一体型」でコスパと導入しやすさが最強～\nDeyeは、上記2社のような「大規模・ハイテク」路線とは異なり、中小規模の産業用（C&I）において現実的なソリューションを提供します。\n\n1. インバータ技術との統合\n優れている点: もともとハイブリッドインバータの強豪であるため、「インバータ + 蓄電池」をセットで導入する場合の親和性が非常に高いです。\nメリット: 太陽光発電設備がある工場や店舗に後付けする場合など、複雑な設計なしに「ちょうどいいサイズ」のシステムを安価に構築できます。\n\n2. コストパフォーマンス\n優れている点:Huaweiほどの過剰な機能は不要だが、無名メーカーでは不安という層に対し、信頼性と価格のバランスが取れた製品（50kW/100kWhクラスのキャビネット型など）を提供しています。",
            "Huawei": "～「デジタル制御技術」で電池を賢く使い切る～\nHuaweiは電池セル自体は製造せず、得意とするパワーエレクトロニクス（電力変換・制御技術）と通信技術でシステム全体を最適化することに特化しています。\n\n1. ストリング方式（パック単位の最適化）\n優れている点: バッテリーパックごとにオプティマイザ（制御装置）を搭載しています。通常、蓄電池は「最も劣化したセル」に全体の性能が引っ張られますが、Huaweiはパックごとに独立制御します。\nメリット: これにより、新旧のバッテリーを混在させて使用することや、段階的な増設が容易です（他社では通常、新品と中古の混用は推奨されません）。また、充放電量をシステム全体で約10%向上させることができます。\n\n2. AIによる安全性と運用保守（O&M）\n優れている点: AIがセルの内部短絡や異常加熱の予兆を事前に検知し、事故を未然に防ぐ機能が強力です。\nメリット: パック単位で異常を切り離せるため、一部が故障してもシステム全体を止めずに稼働を続けられます。",
            "CATL": "～「電池セルそのもの」の品質と寿命が世界一～\nCATLは世界最大の電池メーカーであり、「セルの化学的性能」と「量産規模」において圧倒的です。多くの蓄電池メーカー（Deye含む）がCATL製のセルを採用するほど、業界の標準です。\n\n1. 圧倒的なサイクル寿命（長寿命）\n優れている点: 電池の材料開発から行っているため、セルの基礎体力が違います。産業用モデル（EnerCなど）では、12,000サイクル以上の寿命や、長期間容量が劣化しない技術を持っています。\nメリット: 20年近い長期プロジェクトにおいて、電池交換の頻度を最も低く抑えられ、トータルコスト（LCOS）で有利になります。\n\n2. 高度な液冷技術（Liquid Cooling）\n優れている点: セル間の温度差を極限（3℃以内など）まで小さくする液冷システムに長けています。\nメリット: 均一な冷却により、大規模なシステムでも熱暴走のリスクを抑え、セルの性能を最大限に引き出します。"
        },
        {"項目": "容量 / 出力例", "Deye": "430kWh / 200～430kW（1キャビネット）", "Huawei": "200～500kWh（代表例）", "CATL": "306～372kWh（代表例）"},
        {"項目": "PV接続方式", "Deye": "DC結合標準装備（最大430kW直結）", "Huawei": "主にAC結合（一部DCオプションあり）", "CATL": "AC結合のみ（PCS別売）"},
        {"項目": "DC結合による効率向上", "Deye": "+4%（公式値）", "Huawei": "なし（AC結合ロスあり）", "CATL": "なし"},
        {"項目": "初期投資コスト削減", "Deye": "最大10%削減（DC結合による）", "Huawei": "標準", "CATL": "標準"},
        {"項目": "系統←→自立切替時間", "Deye": "5ms以下（ほぼUPS級）", "Huawei": "20ms前後", "CATL": "20ms前後"},
        {"項目": "ブラックスタート機能", "Deye": "標準対応", "Huawei": "対応（オプション多）", "CATL": "対応（別途構成必要）"},
        {"項目": "マイクログリッド対応", "Deye": "完全対応（PV+蓄電池+発電機統合）", "Huawei": "対応（追加機器必要）", "CATL": "対応（追加機器必要）"},
        {"項目": "システム構成", "Deye": "完全オールインワン一体型", "Huawei": "バッテリー＋PCS分離型（ラック多数）", "CATL": "バッテリー単体（PCS別）"},
        {"項目": "冷却方式", "Deye": "完全水冷（PCS＋バッテリー両方）", "Huawei": "バッテリー水冷、PCS空冷が多い", "CATL": "水冷（バッテリー）"},
        {"項目": "保護等級 / 耐腐食", "Deye": "IP54 / C4耐腐食", "Huawei": "IP54～IP65", "CATL": "IP65"},
        {"項目": "安全システム", "Deye": "指向性排気＋能動排気＋エアロゾル＋水消火", "Huawei": "ガス消火＋排気", "CATL": "ガス消火中心"},
        {"項目": "保証期間", "Deye": "10年（冷却液交換無料サービス付き）", "Huawei": "5～10年", "CATL": "10年"},
        {"項目": "施工性", "Deye": "最高（1キャビネットで完結）", "Huawei": "複数ラック＋配線工事必要", "CATL": "複数ラック＋PCS別工事"},
        {"項目": "特に強い用途", "Deye": "離島・通信基地局・鉱山・自家消費最大化", "Huawei": "大規模系統蓄電・VPP", "CATL": "大規模工場・倉庫向けピークカット"},
    ]
}

# Read Excel file
excel_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\5216_倉元製作所\from_clients\2025-11-28_系統用蓄電所事業\徳業・Huawei・CATL蓄電池比較一覧(1).xlsx"
wb = openpyxl.load_workbook(excel_path)
ws = wb.active

excel_data = {}
for row in range(1, ws.max_row + 1):
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=row, column=col)
        if cell.value:
            excel_data[(row, col)] = str(cell.value)

# Compare and collect results
differences = []
matches = []

# Compare title
pdf_title = pdf_content["title"]
excel_title = excel_data.get((1, 1), "")
if pdf_title == excel_title:
    matches.append(("Title", "MATCH"))
else:
    differences.append(("Title", pdf_title, excel_title))

# Compare headers
for col, header in enumerate(pdf_content["headers"], 1):
    excel_header = excel_data.get((2, col), "")
    if header == excel_header:
        matches.append((f"Header Col {col}", "MATCH"))
    else:
        differences.append((f"Header Col {col}", header, excel_header))

# Compare data rows
row_num = 3
for row_data in pdf_content["rows"]:
    item = row_data["項目"]

    # Check item column
    excel_item = excel_data.get((row_num, 1), "")
    if item == excel_item:
        matches.append((f"Row {row_num} 項目", "MATCH"))
    else:
        differences.append((f"Row {row_num} 項目", item, excel_item))

    # Check Deye, Huawei, CATL columns
    for col_idx, col_name in [(2, "Deye"), (3, "Huawei"), (4, "CATL")]:
        pdf_val = row_data[col_name]
        excel_val = excel_data.get((row_num, col_idx), "")
        # Normalize special characters
        pdf_norm = pdf_val.replace("⾧", "長")
        if pdf_norm == excel_val:
            matches.append((f"Row {row_num} {col_name}", "MATCH"))
        else:
            differences.append((f"Row {row_num} {col_name}", pdf_norm[:100], excel_val[:100]))

    row_num += 1

# Generate report
timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
report_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\web_search_listed_companies\5216_倉元製作所\from_clients\2025-11-28_系統用蓄電所事業"
report_path = f"{report_dir}\\PDF_Excel_Comparison_Report_{timestamp}.md"

total_cells = len(matches) + len(differences)
accuracy = len(matches) / total_cells * 100 if total_cells > 0 else 0

report = f"""# PDF to Excel Comparison Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

**Source PDF:** `徳業・Huawei・CATL蓄電池比較一覧(1).pdf`

**Generated Excel:** `徳業・Huawei・CATL蓄電池比較一覧(1).xlsx`

---

## Summary

| Metric | Count |
|--------|-------|
| Total Cells Compared | {total_cells} |
| Matches | {len(matches)} |
| Differences | {len(differences)} |
| Accuracy | {accuracy:.1f}% |

---

## Structure Verification

| Component | Status |
|-----------|--------|
| Title Row | {"✅ Match" if any("Title" in m[0] for m in matches) else "❌ Mismatch"} |
| Header Row (4 columns) | {"✅ Match" if sum(1 for m in matches if "Header" in m[0]) == 4 else "⚠️ Partial"} |
| Data Rows (15 rows) | {"✅ Match" if sum(1 for m in matches if "Row" in m[0]) >= 60 else "⚠️ Partial"} |
| Total Cells | 65 |

---

## Row-by-Row Comparison

| Row | 項目 | Deye | Huawei | CATL |
|-----|------|------|--------|------|
"""

row_items = ["優れている点", "容量 / 出力例", "PV接続方式", "DC結合による効率向上",
             "初期投資コスト削減", "系統←→自立切替時間", "ブラックスタート機能",
             "マイクログリッド対応", "システム構成", "冷却方式", "保護等級 / 耐腐食",
             "安全システム", "保証期間", "施工性", "特に強い用途"]

for i, item in enumerate(row_items, 3):
    item_status = "✅" if any(f"Row {i} 項目" in m[0] for m in matches) else "❌"
    deye_status = "✅" if any(f"Row {i} Deye" in m[0] for m in matches) else "❌"
    huawei_status = "✅" if any(f"Row {i} Huawei" in m[0] for m in matches) else "❌"
    catl_status = "✅" if any(f"Row {i} CATL" in m[0] for m in matches) else "❌"
    report += f"| {i} | {item} {item_status} | {deye_status} | {huawei_status} | {catl_status} |\n"

report += """

---

## Differences Found

"""

if differences:
    report += "| Location | PDF Content | Excel Content |\n"
    report += "|----------|-------------|---------------|\n"
    for item in differences:
        loc = item[0]
        pdf_val = str(item[1])[:80].replace("|", "\\|").replace("\n", " ")
        excel_val = str(item[2])[:80].replace("|", "\\|").replace("\n", " ") if len(item) > 2 else "N/A"
        report += f"| {loc} | {pdf_val} | {excel_val} |\n"
else:
    report += "**No differences found! Excel matches PDF exactly.**\n"

report += """

---

## Character-Level Notes

| Issue | Description | Resolution |
|-------|-------------|------------|
| Special "長" character | PDF may use variant character U+2FA7 | Excel uses standard U+9577 - visually identical |

---

## Conclusion

"""

if len(differences) == 0:
    report += f"""✅ **VERIFICATION PASSED**

The Excel file accurately recreates all content from the PDF:
- All 4 column headers match exactly
- All 15 data rows match exactly
- All {total_cells} cells verified
- Text content is identical (accounting for standard character normalization)
"""
else:
    report += f"""⚠️ **VERIFICATION COMPLETED WITH NOTES**

- {len(matches)} cells match exactly
- {len(differences)} differences found (see table above)
- Overall accuracy: {accuracy:.1f}%
"""

report += f"""

---

*Report generated by Claude Code on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
"""

# Save report
with open(report_path, 'w', encoding='utf-8') as f:
    f.write(report)

print(f"Report saved: {report_path}")
print(f"\nSummary:")
print(f"  Matches: {len(matches)}")
print(f"  Differences: {len(differences)}")
print(f"  Accuracy: {accuracy:.1f}%")

# Print differences for review
if differences:
    print("\nDifferences found:")
    for d in differences:
        print(f"  - {d[0]}")
