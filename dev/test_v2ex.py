#!/usr/bin/env python3
"""
测试单个信号源
"""
import sys
import os

sys.path.insert(0, r"D:\HermesAgent\Workspace\newspaper-daily")

from sources.signals.v2ex import V2exScraper

print("测试V2EX抓取器...")
scraper = V2exScraper()
signals = scraper.scrape()
print(f"共获取 {len(signals)} 个信号")
