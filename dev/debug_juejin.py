#!/usr/bin/env python3
"""调试掘金抓取问题"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import re
import json

def debug_juejin():
    url = "https://juejin.cn/hot/articles"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
    }

    try:
        print(f"访问: {url}")
        resp = requests.get(url, headers=headers, timeout=10)
        resp.encoding = resp.apparent_encoding
        print(f"状态码: {resp.status_code}")
        print(f"响应长度: {len(resp.text)} 字节")
        
        # 检查是否被重定向或屏蔽
        print(f"最终URL: {resp.url}")
        
        # 查找script标签中的数据
        print("\n=== 检查script标签 ===")
        # 使用正则表达式查找可能的文章数据
        patterns = [
            r'"article_id":"(\d+)"',
            r'"content_id":"(\d+)"',
            r'"title":"([^"]+)"'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, resp.text)
            print(f"模式 '{pattern}' 匹配 {len(matches)} 次")
            if matches and len(matches) > 0:
                print(f"  示例: {matches[0]}")
        
        # 查找链接
        print("\n=== 检查文章链接 ===")
        article_pattern = r'href="(/post/[a-zA-Z0-9]+)"'
        article_matches = re.findall(article_pattern, resp.text)
        print(f"找到 {len(article_matches)} 个文章链接")
        
        if article_matches:
            print("前3个链接:")
            for i, match in enumerate(article_matches[:3]):
                print(f"  {i+1}. {match}")
        
        # 查找可能的JSON数据块
        print("\n=== 查找JSON数据块 ===")
        json_pattern = r'window\.__NUXT__\s*=\s*({.*?});'
        json_matches = re.findall(json_pattern, resp.text, re.DOTALL)
        print(f"找到 {len(json_matches)} 个NUXT数据块")
        
        if json_matches:
            try:
                data = json.loads(json_matches[0])
                print(f"JSON键: {list(data.keys())[:5]}")
            except:
                print("JSON解析失败")
        
        # 检查是否有反爬机制
        if "验证" in resp.text or "captcha" in resp.text.lower():
            print("\n⚠️ 检测到可能需要验证")
            
        # 保存部分HTML用于分析
        with open("juejin_debug.html", "w", encoding="utf-8") as f:
            f.write(resp.text[:50000])  # 只保存前50KB
        print(f"\n已保存部分HTML到 juejin_debug.html")
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    debug_juejin()