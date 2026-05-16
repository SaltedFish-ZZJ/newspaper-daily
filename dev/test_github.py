import sys
import os
sys.path.insert(0, r"D:\HermesAgent\Workspace\newspaper-daily")

from sources.signals.github_trending import GithubTrendingScraper

scraper = GithubTrendingScraper()
signals = scraper.scrape()

print(f"\n共获取 {len(signals)} 个信号\n")

for i, sig in enumerate(signals[:10], 1):
    print(f"{i}. {sig.title}")
    print(f"   Stars: {sig.extra.get('total_stars', 0)} (今日 +{sig.extra.get('today_stars', 0)})")
    print(f"   语言: {sig.extra.get('language', '未知')}")
    print(f"   描述: {sig.description[:80]}")
    print()
