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

resp = requests.post(url, json=data, headers=headers, timeout=10)
if resp.status_code == 200:
    result = resp.json()
    articles = result.get("data", {}).get("hotRankList", [])
    
    if articles:
        print(f"文章数量: {len(articles)}")
        
        # 检查第一篇文章的详细结构
        article = articles[0]
        print("\n第一篇文章详细结构:")
        for key, value in article.items():
            if isinstance(value, (str, int, float, bool)):
                print(f"  {key}: {value}")
            else:
                print(f"  {key}: {type(value)}")
        
        # 检查templateMaterial
        template = article.get("templateMaterial", {})
        if template:
            print("\ntemplateMaterial结构:")
            for key, value in template.items():
                if isinstance(value, (str, int, float, bool)):
                    print(f"  {key}: {value}")
                else:
                    print(f"  {key}: {type(value)}")
            
            # 查找标题
            if template.get("widgetTitle"):
                print(f"\n标题: {template['widgetTitle']}")
            elif template.get("title"):
                print(f"\n标题: {template['title']}")
        
        # 显示前3篇文章
        print("\n前3篇文章:")
        for i, article in enumerate(articles[:3]):
            template = article.get("templateMaterial", {})
            title = template.get("widgetTitle", template.get("title", "无标题"))
            item_id = article.get("itemId", "")
            url = f"https://36kr.com/p/{item_id}" if item_id else ""
            print(f"{i+1}. {title[:50]}")
            print(f"   URL: {url}")