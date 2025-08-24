import pandas as pd
from datetime import datetime

# 過去10年間の主要な災害イベントをまとめる
# データソース：気象庁、内閣府防災情報等
disaster_events = [
    # 2015年
    {'date': '2015-09-10', 'type': '台風', 'name': '平成27年台風18号（関東・東北豪雨）', 'magnitude': 'major'},
    
    # 2016年  
    {'date': '2016-04-14', 'type': '地震', 'name': '熊本地震（前震）', 'magnitude': 'M6.5'},
    {'date': '2016-04-16', 'type': '地震', 'name': '熊本地震（本震）', 'magnitude': 'M7.3'},
    {'date': '2016-08-30', 'type': '台風', 'name': '台風10号（東北・北海道豪雨）', 'magnitude': 'major'},
    {'date': '2016-10-21', 'type': '地震', 'name': '鳥取県中部地震', 'magnitude': 'M6.6'},
    
    # 2017年
    {'date': '2017-07-05', 'type': '豪雨', 'name': '平成29年7月九州北部豪雨', 'magnitude': 'major'},
    {'date': '2017-10-23', 'type': '台風', 'name': '台風21号', 'magnitude': 'major'},
    
    # 2018年
    {'date': '2018-06-18', 'type': '地震', 'name': '大阪府北部地震', 'magnitude': 'M6.1'},
    {'date': '2018-07-06', 'type': '豪雨', 'name': '平成30年7月豪雨（西日本豪雨）', 'magnitude': 'catastrophic'},
    {'date': '2018-09-04', 'type': '台風', 'name': '台風21号（関西国際空港浸水）', 'magnitude': 'catastrophic'},
    {'date': '2018-09-06', 'type': '地震', 'name': '北海道胆振東部地震', 'magnitude': 'M6.7'},
    
    # 2019年
    {'date': '2019-06-18', 'type': '地震', 'name': '山形県沖地震', 'magnitude': 'M6.7'},
    {'date': '2019-08-28', 'type': '豪雨', 'name': '令和元年8月九州北部豪雨', 'magnitude': 'major'},
    {'date': '2019-09-09', 'type': '台風', 'name': '台風15号（房総半島台風）', 'magnitude': 'catastrophic'},
    {'date': '2019-10-12', 'type': '台風', 'name': '台風19号（令和元年東日本台風）', 'magnitude': 'catastrophic'},
    
    # 2020年
    {'date': '2020-07-04', 'type': '豪雨', 'name': '令和2年7月豪雨（熊本豪雨）', 'magnitude': 'catastrophic'},
    {'date': '2020-09-07', 'type': '台風', 'name': '台風10号', 'magnitude': 'major'},
    
    # 2021年
    {'date': '2021-02-13', 'type': '地震', 'name': '福島県沖地震', 'magnitude': 'M7.3'},
    {'date': '2021-07-03', 'type': '豪雨', 'name': '熱海市土石流災害', 'magnitude': 'major'},
    {'date': '2021-08-13', 'type': '豪雨', 'name': '令和3年8月豪雨', 'magnitude': 'major'},
    
    # 2022年
    {'date': '2022-03-16', 'type': '地震', 'name': '福島県沖地震', 'magnitude': 'M7.4'},
    {'date': '2022-06-19', 'type': '地震', 'name': '石川県能登地方地震', 'magnitude': 'M5.4'},
    {'date': '2022-09-18', 'type': '台風', 'name': '台風14号', 'magnitude': 'major'},
    
    # 2023年
    {'date': '2023-05-05', 'type': '地震', 'name': '石川県能登地方地震', 'magnitude': 'M6.5'},
    {'date': '2023-06-02', 'type': '豪雨', 'name': '令和5年梅雨前線豪雨', 'magnitude': 'major'},
    {'date': '2023-08-06', 'type': '台風', 'name': '台風6号', 'magnitude': 'major'},
    
    # 2024年
    {'date': '2024-01-01', 'type': '地震', 'name': '令和6年能登半島地震', 'magnitude': 'M7.6'},
    {'date': '2024-04-03', 'type': '地震', 'name': '台湾東部沖地震', 'magnitude': 'M7.4'},
    {'date': '2024-08-08', 'type': '地震', 'name': '日向灘地震', 'magnitude': 'M7.1'},
    {'date': '2024-08-29', 'type': '台風', 'name': '台風10号', 'magnitude': 'major'},
]

# DataFrameに変換
df_disasters = pd.DataFrame(disaster_events)
df_disasters['date'] = pd.to_datetime(df_disasters['date'])
df_disasters = df_disasters.sort_values('date')

# CSVファイルに保存
df_disasters.to_csv('disaster_events.csv', index=False, encoding='utf-8-sig')

# 災害タイプ別の集計
print("災害タイプ別の件数:")
print(df_disasters['type'].value_counts())
print(f"\n総災害イベント数: {len(df_disasters)}")

# 年別の集計
df_disasters['year'] = df_disasters['date'].dt.year
print("\n年別災害件数:")
print(df_disasters['year'].value_counts().sort_index())

print("\n災害イベントデータを disaster_events.csv に保存しました")