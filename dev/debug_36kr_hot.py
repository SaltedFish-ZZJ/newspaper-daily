import requests
import json
from datetime import datetime

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Content-Type': 'application/json',
    'Referer': 'https://36kr.com/'
}

url = 'https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot'
data = {
    "partner_id": "wap",
    "param": {
        "siteId": 1,
        "platformId": 2
    },
    "timestamp": int(datetime.now().timestamp())
}

print("请求36氪热榜API...")
resp = requests.post(url, json=data, headers=headers, timeout=10)
print(f"状态码: {resp.status_code}")

if resp.status_code == 200:
    result = resp.json()
    print(f"响应结构: {list(result.keys())}")
    
    if result.get("data"):
        data = result["data"]
        print(f"data类型: {type(data)}")
        print(f"data键: {list(data.keys()) if isinstance(data, dict) else '非字典'}")
        
        if isinstance(data, dict) and data.get("hotRankList"):
            articles = data["hotRankList"]
            print(f"hotRankList类型: {type(articles)}")
            print(f"文章数量: {len(articles)}")
            
            if articles:
                print("\n第一篇文章结构:")
                article = articles[0]
                print(f"键: {list(article.keys())}")
                print(f"title: {article.get('title', '无标题')}")
                print(f"itemId: {article.get('itemId', '无ID')}")
        else:
            print("无hotRankList")
    else:
        print("无data")
else:
    print(f"响应: {resp.text[:200]}")