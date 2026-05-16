import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import re
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

print("调试钛媒体...")
url = 'https://www.tmtpost.com'
resp = requests.get(url, headers=headers, timeout=10)
print(f"状态码: {resp.status_code}")

soup = BeautifulSoup(resp.content, 'html.parser')
all_links = soup.find_all("a", href=True)
article_ids = []

for link in all_links:
    href = link.get("href", "")
    match = re.match(r"https://www\.tmtpost\.com/(\d+)(?:\.html)?", href)
    if match:
        article_ids.append(match.group(1))

print(f"找到 {len(article_ids)} 个文章ID")
if article_ids:
    print("前5个ID:")
    for aid in article_ids[:5]:
        print(f"  - {aid}")
    
    # 测试获取文章详情
    print("\n测试获取文章详情...")
    article_id = article_ids[0]
    detail_url = f"https://api.tmtpost.com/v1/posts/{article_id}"
    print(f"请求: {detail_url}")
    
    resp2 = requests.get(detail_url, headers=headers, timeout=5)
    print(f"状态码: {resp2.status_code}")
    
    if resp2.status_code == 200:
        data = resp2.json()
        print(f"响应结构: {list(data.keys())}")
        if data.get("data"):
            article = data["data"]
            title = article.get("title", "")
            print(f"标题: {title[:50]}")
        else:
            print("无data字段")
    else:
        print(f"响应: {resp2.text[:200]}")