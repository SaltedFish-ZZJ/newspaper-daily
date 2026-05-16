"""测试国内信号源连通性"""
import requests
from bs4 import BeautifulSoup

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def test_source(name, url, timeout=15):
    print(f"\n测试 {name}...")
    print(f"URL: {url}")
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout, verify=False)
        print(f"状态码: {resp.status_code}")
        print(f"响应长度: {len(resp.text)} 字节")
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, 'html.parser')
            title = soup.title.string if soup.title else "无标题"
            print(f"页面标题: {title[:50]}")
            return True
    except Exception as e:
        print(f"❌ 错误: {e}")
    return False

print("=" * 50)
print("国内信号源连通性测试")
print("=" * 50)

sources = [
    ("掘金热门", "https://juejin.cn/hot/articles"),
    ("掘金前端", "https://juejin.cn/frontend"),
    ("36氪首页", "https://36kr.com/"),
    ("36氪快讯", "https://36kr.com/newsflashes"),
    ("少数派", "https://sspai.com/"),
    ("开源中国", "https://www.oschina.net/"),
    ("知乎热榜", "https://www.zhihu.com/hot"),
    ("SegmentFault热门", "https://segmentfault.com/hottest"),
]

results = {}
for name, url in sources:
    results[name] = test_source(name, url)

print("\n" + "=" * 50)
print("测试结果汇总")
print("=" * 50)
for name, ok in results.items():
    status = "✅ 可用" if ok else "❌ 不可用"
    print(f"{name}: {status}")