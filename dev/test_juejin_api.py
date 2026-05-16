#!/usr/bin/env python3
"""测试掘金API"""

import requests
import json

def test_juejin_api():
    # 尝试掘金的API端点
    api_urls = [
        "https://api.juejin.cn/content_api/v1/article/query_list",
        "https://api.juejin.cn/recommend_api/v1/article/recommend_cate_feed",
        "https://api.juejin.cn/content_api/v1/article/query_rank",
    ]
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Content-Type": "application/json",
        "Referer": "https://juejin.cn/",
        "Origin": "https://juejin.cn"
    }
    
    # 推荐文章的请求体
    payload = {
        "id_type": 2,
        "sort_type": 200,
        "cursor": "0",
        "limit": 20
    }
    
    for url in api_urls:
        print(f"\n测试: {url}")
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=10)
            print(f"状态码: {resp.status_code}")
            
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    print(f"响应键: {list(data.keys())}")
                    if "data" in data:
                        items = data["data"]
                        if isinstance(items, list) and len(items) > 0:
                            print(f"找到 {len(items)} 条数据")
                            # 显示第一个项目的键
                            if items[0]:
                                print(f"数据结构: {list(items[0].keys())}")
                        else:
                            print("data为空或非列表")
                except:
                    print(f"响应内容: {resp.text[:200]}")
            else:
                print(f"响应: {resp.text[:200]}")
                
        except Exception as e:
            print(f"错误: {e}")
    
    # 尝试热门标签
    print("\n\n测试热门标签:")
    tag_url = "https://api.juejin.cn/tag_api/v1/query_tag_list"
    tag_payload = {
        "key_word": "",
        "cursor": "0",
        "limit": 20
    }
    
    try:
        resp = requests.post(tag_url, headers=headers, json=tag_payload, timeout=10)
        print(f"状态码: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            if "data" in data and data["data"]:
                tags = data["data"]
                print(f"热门标签: {len(tags)} 个")
                for tag in tags[:5]:
                    print(f"  - {tag.get('tag_name', '未知')}")
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    test_juejin_api()