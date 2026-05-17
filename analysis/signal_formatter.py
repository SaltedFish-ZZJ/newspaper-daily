"""
信号输出格式化器
将信号源数据转换为Obsidian Markdown格式
"""
from datetime import datetime
from typing import List
import os
from sources.signals.base import Signal


def generate_signal_report(source_name: str, signals: List[Signal]) -> str:
    """生成信号源的Markdown报告"""
    today = datetime.now().strftime("%Y年%m月%d日")

    lines = []
    lines.append(f"# 🚀 {source_name} - {today}")
    lines.append("")
    lines.append("---")
    lines.append("")

    for i, signal in enumerate(signals, 1):
        lines.append(f"**{i}. [{signal.title}]({signal.url})**")

        # 显示描述
        if signal.description:
            lines.append(f"> {signal.description}")

        # 显示标签
        if signal.tags:
            tags_str = " ".join([f"`{tag}`" for tag in signal.tags])
            lines.append(f"> {tags_str}")

        # 显示分数信息
        if signal.source == "github":
            total = signal.extra.get("total_stars", 0)
            today_s = signal.extra.get("today_stars", 0)
            rate = signal.extra.get("growth_rate", 0)
            lines.append(f"> ⭐ {total} (今日 +{today_s}) | 增速 {rate}%")

        lines.append("")

    lines.append("---")
    lines.append(f"*生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    lines.append("")

    return "\n".join(lines)


def save_signal_report(source_name: str, content: str, output_dir: str) -> str:
    """保存信号报告到文件"""
    today = datetime.now().strftime("%Y-%m-%d")
    safe_name = "".join(c if c.isalnum() else "_" for c in source_name)

    # 创建信号源专属文件夹
    source_dir = os.path.join(output_dir, safe_name)
    os.makedirs(source_dir, exist_ok=True)

    # 文件名为日期.md
    filename = f"{today}.md"
    filepath = os.path.join(source_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return filepath
