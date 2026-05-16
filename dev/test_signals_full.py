#!/usr/bin/env python3
"""
信号源抓取测试（完整版）
"""
import sys
import os
from datetime import datetime

sys.path.insert(0, r"D:\HermesAgent\Workspace\newspaper-daily")

from sources.signals import ALL_SIGNAL_SCRAPERS
from analysis.signal_formatter import generate_signal_report, save_signal_report
import config

print("=" * 50)
print("🚀 信号源抓取测试（3个源）")
print("=" * 50)

all_signals = {}

for ScraperClass in ALL_SIGNAL_SCRAPERS:
    scraper = ScraperClass()
    print(f"\n正在抓取: {scraper.name}")
    print("-" * 30)

    try:
        signals = scraper.scrape()
        all_signals[scraper.name] = signals
        print(f"✓ {scraper.name}: 共获取 {len(signals)} 个信号")
    except Exception as e:
        print(f"✗ {scraper.name} 抓取失败: {e}")
        all_signals[scraper.name] = []

print("\n" + "=" * 50)
print("正在生成信号报告...")

for source_name, signals in all_signals.items():
    if not signals:
        continue

    report = generate_signal_report(source_name, signals)
    filepath = save_signal_report(source_name, report, config.OPPORTUNITIES_OUTPUT_DIR)
    print(f"✓ {source_name}: {filepath}")

print("\n" + "=" * 50)
total = sum(len(signals) for signals in all_signals.values())
print(f"📊 统计: 共抓取 {total} 个信号")
print(f"✅ 文件已保存到: {config.OPPORTUNITIES_OUTPUT_DIR}")
