import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash')

prompt = """
日特建設株式会社の人的資本分析を行ってください：

基本データ:
- 創業: 1947年
- 従業員数: 1,187名
- 売上高: 639億円 (2024年)
- 事業内容: 特殊土木、地盤改良、法面工事

従業員構成:
- 地域別: 東京229名、大阪169名、九州125名、東北114名、札幌・北陸95名、広島90名、名古屋89名、海外20名
- 年齢: 20代19.7%、30代14.7%
- 育休取得率: 男女とも100%

資格保有状況:
- 1級土木施工管理技士: 648名
- 2級土木施工管理技士: 526名
- 測量士・測量士補: 290名
- 斜面施工管理技術者: 173名
- 地すべり防止工事士: 114名
- 技術士・技術士補: 109名

技術力:
- 特許出願: 764件
- 独自工法: 50以上

以下の観点で分析してください：
1. 人的資本の強みと課題
2. 建設業界における競争優位性
3. 人材投資のROI評価
4. 投資家向け重要KPI
5. 改善提案

詳細な分析を日本語で提供してください。
"""

response = model.generate_content(prompt)
print(response.text)
