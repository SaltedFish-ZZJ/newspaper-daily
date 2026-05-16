import requests
import re
import json
from datetime import datetime

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'zh-CN,zh;q=0.9',
}

def test_huxiu_api():
    """测试虎嗅API"""
    print("\n=== 测试虎嗅API ===")
    try:
        # 虎嗅移动端API
        api_url = 'https://m.huxiu.com/api/article/getlist'
        data = {
            'page': 1,
            'pagesize': 20,
            'type': 0,  # 0: 推荐, 1: 最新
            'timestamp': int(datetime.now().timestamp())
        }
        resp = requests.post(api_url, json=data, headers=headers, timeout=10)
        print(f"状态码: {resp.status_code}")
        if resp.status_code == 200:
            result = resp.json()
            print(f"响应结构: {list(result.keys())}")
            if result.get('data'):
                articles = result['data']
                if isinstance(articles, list):
                    print(f"获取到 {len(articles)} 篇文章")
                    for article in articles[:3]:
                        title = article.get('title', '')
                        print(f"  - {title[:50]}")
                    return True
        return False
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_tmtpost_web():
    """测试钛媒体网页"""
    print("\n=== 测试钛媒体网页 ===")
    try:
        url = 'https://www.tmtpost.com'
        resp = requests.get(url, headers=headers, timeout=10)
        print(f"状态码: {resp.status_code}")
        if resp.status_code == 200:
            # 查找文章ID
            article_ids = re.findall(r'data-id="(\d+)"', resp.text)
            if article_ids:
                print(f"找到 {len(article_ids)} 个文章ID")
                # 获取文章详情
                for article_id in article_ids[:3]:
                    detail_url = f'https://api.tmtpost.com/v1/posts/{article_id}'
                    detail_resp = requests.get(detail_url, headers=headers, timeout=5)
                    if detail_resp.status_code == 200:
                        detail = detail_resp.json()
                        title = detail.get('data', {}).get('title', '')
                        print(f"  - {title[:50]}")
                return True
        return False
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_infoq_web():
    """测试InfoQ网页"""
    print("\n=== 测试InfoQ网页 ===")
    try:
        url = 'https://www.infoq.cn'
        resp = requests.get(url, headers=headers, timeout=10)
        print(f"状态码: {resp.status_code}")
        if resp.status_code == 200:
            # InfoQ文章链接格式
            article_links = re.findall(r'href="(/article/[^"]+)"', resp.text)
            if article_links:
                print(f"找到 {len(article_links)} 个文章链接")
                for link in article_links[:3]:
                    print(f"  - https://www.infoq.cn{link}")
                return True
        return False
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_36kr_hot():
    """测试36氪热榜"""
    print("\n=== 测试36氪热榜 ===")
    try:
        # 36氪热榜API
        api_url = 'https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot'
        data = {
            "partner_id": "wap",
            "param": {
                "siteId": 1,
                "platformId": 2
            },
            "timestamp": int(datetime.now().timestamp())
        }
        resp = requests.post(api_url, json=data, headers=headers, timeout=10)
        print(f"状态码: {resp.status_code}")
        if resp.status_code == 200:
            result = resp.json()
            print(f"响应结构: {list(result.keys())}")
            if result.get('data', {}).get('hotRankList'):
                articles = result['data']['hotRankList']
                print(f"获取到 {len(articles)} 篇热文")
                for article in articles[:3]:
                    title = article.get('title', '')
                    print(f"  - {title[:50]}")
                return True
        return False
    except Exception as e:
        print(f"错误: {e}")
        return False

if __name__ == '__main__':
    print("测试新信号源API")
    print("=" * 50)
    
    results = {}
    results['虎嗅API'] = test_huxiu_api()
    results['钛媒体网页'] = test_tmtpost_web()
    results['InfoQ网页'] = test_infoq_web()
    results['36氪热榜'] = test_36kr_hot()
    
    print("\n" + "=" * 50)
    print("测试结果:")
    for name, success in results.items():
        status = "✅ 可用" if success else "❌ 不可用"
        print(f"  {name}: {status}")