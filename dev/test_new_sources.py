"""
测试新信号源：虎嗅、钛媒体、InfoQ
"""

import requests
import re
import json
from datetime import datetime
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'zh-CN,zh;q=0.9',
}

def test_huxiu():
    """测试虎嗅"""
    print("\n=== 测试虎嗅 ===")
    try:
        # 虎嗅API端点
        api_url = 'https://article-api.huxiu.com/api/v2/article/list'
        data = {
            'platform': 'www',
            'is_first': 'false',
            'last_time': int(datetime.now().timestamp()),
            'type': 'recommend',
            'category_id': 0
        }
        resp = requests.post(api_url, json=data, headers=headers, timeout=10)
        if resp.status_code == 200:
            result = resp.json()
            if result.get('data', {}).get('datalist'):
                articles = result['data']['datalist']
                print(f"获取到 {len(articles)} 篇文章")
                for article in articles[:3]:
                    title = article.get('title', '')
                    url = f"https://www.huxiu.com/article/{article.get('id', '')}.html"
                    print(f"  - {title[:50]}")
                    print(f"    URL: {url}")
                return True
            else:
                print(f"API响应: {result.get('message', '无数据')}")
        else:
            print(f"状态码: {resp.status_code}")
    except Exception as e:
        print(f"错误: {e}")
    return False

def test_tmtpost():
    """测试钛媒体"""
    print("\n=== 测试钛媒体 ===")
    try:
        # 钛媒体API
        api_url = 'https://api.tmtpost.com/v1/posts/new'
        params = {
            'limit': 20,
            'fields': 'title,post_id,published,summary',
            'type': 'recommend'
        }
        resp = requests.get(api_url, params=params, headers=headers, timeout=10)
        if resp.status_code == 200:
            result = resp.json()
            if result.get('data'):
                articles = result['data']
                print(f"获取到 {len(articles)} 篇文章")
                for article in articles[:3]:
                    title = article.get('title', '')
                    url = f"https://www.tmtpost.com/{article.get('post_id', '')}"
                    print(f"  - {title[:50]}")
                    print(f"    URL: {url}")
                return True
            else:
                print(f"API响应: {result.get('message', '无数据')}")
        else:
            print(f"状态码: {resp.status_code}")
    except Exception as e:
        print(f"错误: {e}")
    return False

def test_infoq():
    """测试InfoQ"""
    print("\n=== 测试InfoQ ===")
    try:
        # InfoQ API
        api_url = 'https://www.infoq.cn/public/v1/my/recommond'
        data = {
            "size": 20,
            "score": 0,
            "type": 1
        }
        resp = requests.post(api_url, json=data, headers=headers, timeout=10)
        if resp.status_code == 200:
            result = resp.json()
            if result.get('data'):
                articles = result['data']
                print(f"获取到 {len(articles)} 篇文章")
                for article in articles[:3]:
                    title = article.get('article_title', '')
                    url = f"https://www.infoq.cn/article/{article.get('uuid', '')}"
                    print(f"  - {title[:50]}")
                    print(f"    URL: {url}")
                return True
            else:
                print(f"API响应: {result.get('message', '无数据')}")
        else:
            print(f"状态码: {resp.status_code}")
    except Exception as e:
        print(f"错误: {e}")
    return False

def test_csdn():
    """测试CSDN"""
    print("\n=== 测试CSDN ===")
    try:
        # CSDN热门榜
        api_url = 'https://blog.csdn.net/phoenix/web/blog/hotRank'
        params = {
            'page': 1,
            'pageSize': 20,
            'child_channel': 'news'
        }
        resp = requests.get(api_url, params=params, headers=headers, timeout=10)
        if resp.status_code == 200:
            result = resp.json()
            if result.get('data'):
                articles = result['data']
                print(f"获取到 {len(articles)} 篇文章")
                for article in articles[:3]:
                    title = article.get('articleTitle', '')
                    url = article.get('articleDetailUrl', '')
                    print(f"  - {title[:50]}")
                    print(f"    URL: {url}")
                return True
            else:
                print(f"API响应: {result.get('message', '无数据')}")
        else:
            print(f"状态码: {resp.status_code}")
    except Exception as e:
        print(f"错误: {e}")
    return False

if __name__ == '__main__':
    print("测试新信号源可行性")
    print("=" * 50)
    
    results = {}
    results['虎嗅'] = test_huxiu()
    results['钛媒体'] = test_tmtpost()
    results['InfoQ'] = test_infoq()
    results['CSDN'] = test_csdn()
    
    print("\n" + "=" * 50)
    print("测试结果总结:")
    for name, success in results.items():
        status = "✅ 可用" if success else "❌ 不可用"
        print(f"  {name}: {status}")