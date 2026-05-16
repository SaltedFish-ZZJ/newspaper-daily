"""
测试新信号源：直接网页抓取
"""

import requests
import re
import json
from bs4 import BeautifulSoup
import sys
import os

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9',
}

def analyze_huxiu():
    """分析虎嗅网页"""
    print("\n=== 分析虎嗅 ===")
    try:
        url = 'https://www.huxiu.com'
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, 'html.parser')
            
            # 查找文章链接
            article_links = []
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link['href']
                if '/article/' in href and href.endswith('.html'):
                    title = link.get_text(strip=True)
                    if title and len(title) > 5:
                        article_links.append({
                            'title': title[:60],
                            'url': href if href.startswith('http') else f'https://www.huxiu.com{href}'
                        })
            
            print(f"找到 {len(article_links)} 个文章链接")
            for article in article_links[:3]:
                print(f"  - {article['title']}")
                print(f"    {article['url']}")
            
            # 检查是否有数据在script标签中
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string and 'window.__INITIAL_STATE__' in script.string:
                    print("发现 __INITIAL_STATE__ 数据")
                    break
            
            return len(article_links) > 0
        else:
            print(f"状态码: {resp.status_code}")
    except Exception as e:
        print(f"错误: {e}")
    return False

def analyze_tmtpost():
    """分析钛媒体网页"""
    print("\n=== 分析钛媒体 ===")
    try:
        url = 'https://www.tmtpost.com'
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, 'html.parser')
            
            # 查找文章链接
            article_links = []
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link['href']
                # 钛媒体文章链接格式：/1234567.html 或 /p/1234567
                if re.match(r'^/\d+\.html$', href) or '/p/' in href:
                    title = link.get_text(strip=True)
                    if title and len(title) > 5:
                        article_links.append({
                            'title': title[:60],
                            'url': href if href.startswith('http') else f'https://www.tmtpost.com{href}'
                        })
            
            print(f"找到 {len(article_links)} 个文章链接")
            for article in article_links[:3]:
                print(f"  - {article['title']}")
                print(f"    {article['url']}")
            
            # 检查数据源
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string and 'window.__NEXT_DATA__' in script.string:
                    print("发现 __NEXT_DATA__ 数据")
                    break
            
            return len(article_links) > 0
        else:
            print(f"状态码: {resp.status_code}")
    except Exception as e:
        print(f"错误: {e}")
    return False

def analyze_infoq():
    """分析InfoQ网页"""
    print("\n=== 分析InfoQ ===")
    try:
        url = 'https://www.infoq.cn'
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, 'html.parser')
            
            # 查找文章链接
            article_links = []
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link['href']
                # InfoQ文章链接格式：/article/uuid 或 /news/uuid
                if '/article/' in href or '/news/' in href:
                    title = link.get_text(strip=True)
                    if title and len(title) > 5:
                        article_links.append({
                            'title': title[:60],
                            'url': href if href.startswith('http') else f'https://www.infoq.cn{href}'
                        })
            
            print(f"找到 {len(article_links)} 个文章链接")
            for article in article_links[:3]:
                print(f"  - {article['title']}")
                print(f"    {article['url']}")
            
            # 检查数据源
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string and 'window.__INITIAL_STATE__' in script.string:
                    print("发现 __INITIAL_STATE__ 数据")
                    break
            
            return len(article_links) > 0
        else:
            print(f"状态码: {resp.status_code}")
    except Exception as e:
        print(f"错误: {e}")
    return False

def analyze_csdn_hot():
    """分析CSDN热榜"""
    print("\n=== 分析CSDN热榜 ===")
    try:
        # 直接访问热榜页面
        url = 'https://blog.csdn.net/nav/news'
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, 'html.parser')
            
            # 查找文章链接
            article_links = []
            all_links = soup.find_all('a', href=True)
            for link in all_links:
                href = link['href']
                # CSDN文章链接格式：https://blog.csdn.net/xxx/article/details/xxx
                if 'article/details' in href:
                    title = link.get_text(strip=True)
                    if title and len(title) > 5:
                        article_links.append({
                            'title': title[:60],
                            'url': href
                        })
            
            print(f"找到 {len(article_links)} 个文章链接")
            for article in article_links[:3]:
                print(f"  - {article['title']}")
                print(f"    {article['url']}")
            
            return len(article_links) > 0
        else:
            print(f"状态码: {resp.status_code}")
    except Exception as e:
        print(f"错误: {e}")
    return False

if __name__ == '__main__':
    print("分析新信号源网页结构")
    print("=" * 50)
    
    results = {}
    results['虎嗅'] = analyze_huxiu()
    results['钛媒体'] = analyze_tmtpost()
    results['InfoQ'] = analyze_infoq()
    results['CSDN'] = analyze_csdn_hot()
    
    print("\n" + "=" * 50)
    print("分析结果:")
    for name, success in results.items():
        status = "✅ 可抓取" if success else "❌ 困难"
        print(f"  {name}: {status}")