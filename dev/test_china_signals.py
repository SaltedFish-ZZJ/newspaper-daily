"""测试国内信号源 - 掘金、36氪、少数派"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sources.signals.juejin import JuejinScraper
from sources.signals.thirtysixkr import ThirtySixKrScraper
from sources.signals.sspai import SSPAIScraper

print("=" * 50)
print("测试国内信号源（无需VPN）")
print("=" * 50)

# 测试掘金
print("\n[1/3] 测试掘金...")
try:
    scraper = JuejinScraper()
    signals = scraper.fetch()
    if signals:
        print(f"✅ 掘金成功: {len(signals)} 条")
        for s in signals[:3]:
            print(f"  - {s.title[:50]}...")
    else:
        print("⚠️ 掘金: 无数据")
except Exception as e:
    print(f"❌ 掘金失败: {e}")

# 测试36氪
print("\n[2/3] 测试36氪...")
try:
    scraper = ThirtySixKrScraper()
    signals = scraper.fetch()
    if signals:
        print(f"✅ 36氪成功: {len(signals)} 条")
        for s in signals[:3]:
            print(f"  - {s.title[:50]}...")
    else:
        print("⚠️ 36氪: 无数据")
except Exception as e:
    print(f"❌ 36氪失败: {e}")

# 测试少数派
print("\n[3/3] 测试少数派...")
try:
    scraper = SSPAIScraper()
    signals = scraper.fetch()
    if signals:
        print(f"✅ 少数派成功: {len(signals)} 条")
        for s in signals[:3]:
            print(f"  - {s.title[:50]}...")
    else:
        print("⚠️ 少数派: 无数据")
except Exception as e:
    print(f"❌ 少数派失败: {e}")

print("\n" + "=" * 50)
print("测试完成")
print("=" * 50)
