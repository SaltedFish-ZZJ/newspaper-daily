import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sources.signals.ithome import ITHomeScraper
from sources.signals.tmtpost import TMTPostScraper
from sources.signals.thirtysixkr_hot import ThirtySixKrHotScraper

print("测试IT之家爬虫...")
scraper = ITHomeScraper()
signals = scraper.scrape()
print(f"结果: {len(signals)} 个信号")

print("\n测试钛媒体爬虫...")
scraper2 = TMTPostScraper()
signals2 = scraper2.scrape()
print(f"结果: {len(signals2)} 个信号")

print("\n测试36氪热榜爬虫...")
scraper3 = ThirtySixKrHotScraper()
signals3 = scraper3.scrape()
print(f"结果: {len(signals3)} 个信号")