import requests
import re
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

print("测试博客园...")
url = 'https://www.cnblogs.com'
resp = requests.get(url, headers=headers, timeout=10)
print(f"状态码: {resp.status_code}")

soup = BeautifulSoup(resp.content, 'html.parser')
all_links = soup.find_all('a', href=True)
article_links = []
for link in all_links:
    href = link.get('href', '')
    # 博客园文章链接：https://www.cnblogs.com/username/p/1234567.html
    if re.match(r'https://www\.cnblogs\.com/[a-zA-Z0-9]+/p/\d+\.html', href):
        title = link.get_text(strip=True)
        if title and len(title) > 5:
            article_links.append((title[:60], href))

print(f"找到 {len(article_links)} 个文章链接")
for title, href in article_links[:5]:
    print(f"  - {title}")

print("\n测试开源中国...")
url2 = 'https://www.oschina.net'
resp2 = requests.get(url2, headers=headers, timeout=10)
print(f"状态码: {resp2.status_code}")

soup2 = BeautifulSoup(resp2.content, 'html.parser')
all_links2 = soup2.find_all('a', href=True)
article_links2 = []
for link in all_links2:
    href = link.get('href', '')
    # 开源中国文章链接
    if '/blog/' in href or '/news/' in href or '/question/' in href:
        title = link.get_text(strip=True)
        if title and len(title) > 5:
            article_links2.append((title[:60], href))

print(f"找到 {len(article_links2)} 个文章链接")
for title, href in article_links2[:5]:
    print(f"  - {title}")

print("\n测试IT之家...")
url3 = 'https://www.ithome.com'
resp3 = requests.get(url3, headers=headers, timeout=10)
print(f"状态码: {resp3.status_code}")

soup3 = BeautifulSoup(resp3.content, 'html.parser')
all_links3 = soup3.find_all('a', href=True)
article_links3 = []
for link in all_links3:
    href = link.get('href', '')
    # IT之家文章链接：https://www.ithome.com/0/123/456.htm
    if re.match(r'https://www\.ithome\.com/\d+/\d+/\d+\.htm', href):
        title = link.get_text(strip=True)
        if title and len(title) > 5:
            article_links3.append((title[:60], href))

print(f"找到 {len(article_links3)} 个文章链接")
for title, href in article_links3[:5]:
    print(f"  - {title}")