#!/usr/bin/env python3
"""
测试Product Hunt连通性
"""
import requests

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}

print("测试Product Hunt连通性...")
try:
    resp = requests.get("https://www.producthunt.com", headers=headers, timeout=10)
    print(f"状态码: {resp.status_code}")
    print(f"响应长度: {len(resp.text)} 字节")
    if resp.status_code == 200:
        print("✅ Product Hunt可以访问")
    else:
        print(f"⚠️ Product Hunt返回状态码: {resp.status_code}")
except Exception as e:
    print(f"❌ Product Hunt访问失败: {e}")
