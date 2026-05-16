#!/usr/bin/env python3
"""
newspaper-daily 自检程序
测试所有信号源连通性 + 爬取能力 + 过滤器功能
"""
import sys
import os
import requests
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_connectivity():
    """测试网络连通性"""
    print("=" * 50)
    print("🌐 网络连通性测试")
    print("=" * 50)
    
    targets = {
        "GitHub": "https://github.com/trending",
        "少数派": "https://sspai.com/api/v1/article/index/page/get?limit=1",
        "36氪快讯": "https://36kr.com/newsflashes",
        "36氪热榜": "https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot",
        "IT之家": "https://www.ithome.com",
        "钛媒体": "https://www.tmtpost.com",
        "RSSHub(本地)": "http://localhost:1200",
    }
    
    results = {}
    for name, url in targets.items():
        try:
            start = time.time()
            resp = requests.get(url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            elapsed = time.time() - start
            status = "✅" if resp.status_code == 200 else "⚠️"
            results[name] = resp.status_code == 200
            print(f"  {status} {name}: {resp.status_code} ({elapsed:.1f}s, {len(resp.content)/1024:.1f}KB)")
        except requests.exceptions.ConnectionError:
            print(f"  ❌ {name}: 连接失败")
            results[name] = False
        except requests.exceptions.Timeout:
            print(f"  ⏱️ {name}: 超时(>10s)")
            results[name] = False
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            results[name] = False
    
    return results

def test_scrapers():
    """测试各爬虫实际抓取能力"""
    print("\n" + "=" * 50)
    print("📡 信号源爬虫测试")
    print("=" * 50)
    
    from sources.signals.github_trending import GithubTrendingScraper
    from sources.signals.sspai import SSPAIScraper
    from sources.signals.thirtysixkr import ThirtySixKrScraper
    from sources.signals.ithome import ITHomeScraper
    from sources.signals.tmtpost import TMTPostScraper
    from sources.signals.thirtysixkr_hot import ThirtySixKrHotScraper
    
    scrapers = [
        ("GitHub Trending", GithubTrendingScraper),
        ("少数派", SSPAIScraper),
        ("36氪快讯", ThirtySixKrScraper),
        ("36氪热榜", ThirtySixKrHotScraper),
        ("IT之家", ITHomeScraper),
        ("钛媒体", TMTPostScraper),
    ]
    
    results = {}
    for name, ScraperClass in scrapers:
        try:
            start = time.time()
            scraper = ScraperClass()
            signals = scraper.scrape()
            elapsed = time.time() - start
            
            if len(signals) > 0:
                print(f"  ✅ {name}: {len(signals)}条信号 ({elapsed:.1f}s)")
                print(f"     示例: {signals[0].title[:50]}...")
                results[name] = True
            else:
                print(f"  ⚠️ {name}: 0条信号 ({elapsed:.1f}s)")
                results[name] = False
        except Exception as e:
            print(f"  ❌ {name}: {type(e).__name__}: {e}")
            results[name] = False
    
    return results

def test_filter():
    """测试机会过滤器"""
    print("\n" + "=" * 50)
    print("🔍 机会过滤器测试")
    print("=" * 50)
    
    from analysis.filter import OpportunityFilter
    
    filter_engine = OpportunityFilter()
    
    test_cases = [
        # (标题, 描述, 预期action)
        ("xAI发布Grok Build编程智能体", "", "应该是prototype或更好"),
        ("开源工具替代ChatGPT免费使用", "", "应该被识别为机会"),
        ("小米营收增长20%毛利率提升", "", "纯财经，应该被过滤"),
        ("新趋势：AI自动化工具市场爆发", "", "高价值机会"),
        ("某公司召开年度总结大会", "", "普通新闻，应该ignore"),
        ("今日发布全新API开发工具免费开源", "", "技术机会，应该识别"),
    ]
    
    for title, desc, expected in test_cases:
        result = filter_engine.filter_opportunity(title=title, description=desc)
        status = "✅" if result.action != "ignore" else "⚪"
        print(f"  {status} {title[:30]}...")
        print(f"     能力:{result.ability_score:.1f} 杠杆:{result.leverage_score:.1f} "
              f"时效:{result.timing_score:.1f} 付费:{result.payment_score:.1f} "
              f"总分:{result.total_score:.1f} → {result.action}")
        print(f"     预期: {expected}")
        print()

def test_output():
    """测试输出目录"""
    print("=" * 50)
    print("📁 输出目录检查")
    print("=" * 50)
    
    import config
    
    dirs = [
        ("报纸输出", config.NEWS_OUTPUT_DIR),
        ("机会输出", config.OPPORTUNITIES_OUTPUT_DIR),
    ]
    
    for name, path in dirs:
        if os.path.exists(path):
            files = os.listdir(path)
            print(f"  ✅ {name}: {path}")
            print(f"     包含 {len(files)} 个子目录/文件")
        else:
            print(f"  ⚠️ {name}: {path} (不存在，首次运行会创建)")

def main():
    print("\n" + "🧪 " * 20)
    print("   newspaper-daily 自检程序")
    print("🧪 " * 20 + "\n")
    
    # 1. 网络连通性
    connectivity = test_connectivity()
    
    # 2. 爬虫测试
    scraper_results = test_scrapers()
    
    # 3. 过滤器测试
    test_filter()
    
    # 4. 输出目录
    test_output()
    
    # 汇总
    print("\n" + "=" * 50)
    print("📊 汇总")
    print("=" * 50)
    
    conn_ok = sum(1 for v in connectivity.values() if v)
    scrap_ok = sum(1 for v in scraper_results.values() if v)
    
    print(f"  网络连通: {conn_ok}/{len(connectivity)}")
    print(f"  爬虫正常: {scrap_ok}/{len(scraper_results)}")
    
    if scrap_ok == len(scraper_results):
        print("\n  🎉 全部正常！可以运行 python run_signals.py")
    elif scrap_ok > 0:
        print(f"\n  ⚠️ 部分信号源可用，建议先修复失败的")
    else:
        print(f"\n  ❌ 所有爬虫失败，请检查网络或VPN设置")

if __name__ == "__main__":
    main()
