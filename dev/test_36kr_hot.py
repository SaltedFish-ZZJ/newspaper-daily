import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sources.signals.thirtysixkr_hot import ThirtySixKrHotScraper

print("测试36氪热榜爬虫...")
scraper = ThirtySixKrHotScraper()
signals = scraper.scrape()
print(f"结果: {len(signals)} 个信号")

if signals:
    print("前3个信号:")
    for signal in signals[:3]:
        print(f"  - {signal.title[:50]}")
        print(f"    {signal.url}")