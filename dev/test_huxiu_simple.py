import requests
import re
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

print("测试虎嗅...")
url = 'https://www.huxiu.com'
resp = requests.get(url, headers=headers, timeout=10)
print(f"状态码: {resp.status_code}")

soup = BeautifulSoup(resp.content, 'html.parser')
all_links = soup.find_all('a', href=True)
article_links = []
for link in all_links:
    href = link.get('href', '')
    if '/article/' in href and href.endswith('.html'):
        title = link.get_text(strip=True)
        if title and len(title) > 5:
            article_links.append((title[:50], href))

print(f"找到 {len(article_links)} 个文章链接")
for title, href in article_links[:5]:
    print(f"  - {title}")

# 检查script标签
scripts = soup.find_all('script')
for script in scripts:
    if script.string and 'window.__INITIAL_STATE__' in script.string:
        print("发现 __INITIAL_STATE__ 数据")
        break