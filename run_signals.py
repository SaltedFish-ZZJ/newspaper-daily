#!/usr/bin/env python3
"""
信号源抓取主程序
"""
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sources.signals import ALL_SIGNAL_SCRAPERS
from analysis.signal_formatter import generate_signal_report, save_signal_report
from analysis.filter import OpportunityFilter
from analysis.dashboard import print_dashboard, generate_dashboard
import config


def run_with_articles(all_articles: dict = None):
    """运行信号源抓取，可传入报纸数据一起生成仪表盘"""

# AI相关关键词
AI_KEYWORDS = [
    "AI", "人工智能", "大模型", "LLM", "GPT", "Claude", "Gemini",
    "机器学习", "深度学习", "神经网络", "Transformer", "diffusion",
    "agent", "智能体", "Copilot", "自然语言处理", "NLP",
    "计算机视觉", "CV", "语音识别", "多模态", "AGI",
    "fine-tune", "微调", "训练", "推理", "部署",
    "openai", "anthropic", "deepmind", "meta ai", "mistral",
    "llama", "stable diffusion", "midjourney", "suno",
    "rag", "向量", "embedding", "prompt", "提示工程",
]


def is_ai_related(title: str, description: str = "", tags: list = None) -> bool:
    """判断信号是否与AI相关"""
    text = (title + " " + description).lower()
    for kw in AI_KEYWORDS:
        if kw.lower() in text:
            return True
    # 检查标签
    if tags:
        for tag in tags:
            for kw in AI_KEYWORDS:
                if kw.lower() in tag.lower():
                    return True
    return False


def save_ai_signals(ai_signals: list):
    """保存AI相关信号到单独目录"""
    today = datetime.now().strftime("%Y-%m-%d")
    ai_dir = os.path.join(config.AI_NEWS_OUTPUT_DIR, "signals")
    os.makedirs(ai_dir, exist_ok=True)

    filepath = os.path.join(ai_dir, f"{today}.md")
    lines = []
    # Dataview frontmatter
    lines.append("---")
    lines.append(f"title: \"AI资讯汇总 - {today}\"")
    lines.append(f"date: {today}")
    lines.append(f"source: \"AI聚合\"")
    lines.append(f"type: ai_signal")
    lines.append(f"signal_count: {len(ai_signals)}")
    all_tags = set()
    for sig in ai_signals:
        all_tags.update(sig.tags)
    tags_list = list(all_tags)[:10]
    lines.append(f"tags: [AI, {', '.join(tags_list)}]")
    lines.append("---")
    lines.append("")
    lines.append(f"# 🤖 AI资讯汇总 - {today}")
    lines.append("")
    lines.append(f"共 {len(ai_signals)} 条AI相关信号")
    lines.append("")
    lines.append("---")
    lines.append("")

    for i, sig in enumerate(ai_signals, 1):
        tags_str = " ".join([f"#{t}" for t in sig.tags]) if sig.tags else ""
        lines.append(f"### {i}. [{sig.title}]({sig.url})")
        lines.append(f"来源：{sig.source} {tags_str}")
        if sig.description:
            lines.append(f"> {sig.description[:200]}")
        lines.append("")

    lines.append("---")
    lines.append(f"*生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}*")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return filepath


def main():
    print("=" * 50)
    print("🚀 信号源抓取工具")
    print("=" * 50)
    print()

    all_signals = {}

    # 运行所有信号源抓取器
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

    # 生成报告
    print("\n" + "=" * 50)
    print("正在生成信号报告...")

    saved_files = []
    for source_name, signals in all_signals.items():
        if not signals:
            continue

        report = generate_signal_report(source_name, signals)
        filepath = save_signal_report(source_name, report, config.OPPORTUNITIES_OUTPUT_DIR)
        saved_files.append((source_name, filepath))
        print(f"✓ {source_name}: {filepath}")

    # 运行机会过滤
    print("\n" + "=" * 50)
    print("正在过滤机会...")

    filter_engine = OpportunityFilter()
    opportunities = []

    for source_name, signals in all_signals.items():
        for signal in signals:
            try:
                result = filter_engine.filter_opportunity(
                    title=signal.title,
                    description=signal.description,
                    source=signal.source,
                    url=signal.url
                )
                # 使用action字段判断是否需要行动
                if result.action != "ignore":  # 只要不是ignore就记录
                    opportunities.append({
                        "signal": signal,
                        "result": result,
                    })
            except Exception as e:
                continue

    # 保存机会报告
    if opportunities:
        opp_report = generate_opportunity_report(opportunities)
        today = datetime.now().strftime("%Y-%m-%d")
        opp_file = os.path.join(config.OPPORTUNITIES_OUTPUT_DIR, "opportunities_news", f"{today}.md")
        os.makedirs(os.path.dirname(opp_file), exist_ok=True)
        with open(opp_file, "w", encoding="utf-8") as f:
            f.write(opp_report)
        print(f"✓ 机会报告: {opp_file}")
        print(f"  发现 {len(opportunities)} 个高价值机会")

    # 筛选AI相关信号（去重）
    print("\n" + "=" * 50)
    print("正在筛选AI相关信号...")

    ai_signals = []
    seen_urls = set()
    for source_name, signals in all_signals.items():
        for sig in signals:
            if sig.url in seen_urls:
                continue
            if is_ai_related(sig.title, sig.description, sig.tags):
                seen_urls.add(sig.url)
                ai_signals.append(sig)

    if ai_signals:
        ai_file = save_ai_signals(ai_signals)
        print(f"✓ AI资讯: {ai_file}")
        print(f"  共 {len(ai_signals)} 条AI相关信号")
    else:
        print("  本次没有AI相关信号")

    print("\n" + "=" * 50)
    total = sum(len(signals) for signals in all_signals.values())
    print(f"📊 统计: 共抓取 {total} 个信号, {len(opportunities)} 个机会, {len(ai_signals)} 条AI资讯")
    print(f"✅ 信号报告: {config.OPPORTUNITIES_OUTPUT_DIR}")
    print(f"✅ 机会汇总: {os.path.join(config.OPPORTUNITIES_OUTPUT_DIR, 'opportunities_news')}")
    print(f"✅ AI资讯: {config.AI_NEWS_OUTPUT_DIR}")

    # 终端仪表盘
    if all_articles is None:
        all_articles = {}
    print_dashboard(all_signals, all_articles, ai_signals, opportunities)

    # HTML仪表盘
    dashboard_file = generate_dashboard(all_signals, all_articles, ai_signals, opportunities)
    print(f"Dashboard: {dashboard_file}")


def generate_opportunity_report(opportunities: list) -> str:
    """生成机会汇总报告"""
    today = datetime.now().strftime("%Y年%m月%d日")
    
    lines = []
    lines.append(f"# 💎 高价值机会 - {today}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    for i, opp in enumerate(opportunities, 1):
        signal = opp["signal"]
        result = opp["result"]  # Opportunity对象
        
        lines.append(f"## {i}. [{signal.title}]({signal.url})")
        lines.append("")
        
        if signal.description:
            lines.append(f"> {signal.description[:200]}...")
            lines.append("")
        
        lines.append(f"| 维度 | 分数 | 说明 |")
        lines.append(f"|------|------|------|")
        lines.append(f"| 能力匹配 | {result.ability_score:.1f}/3 | {'可直接做' if result.ability_score >= 2.5 else '需学习'} |")
        lines.append(f"| 收益杠杆 | {result.leverage_score:.1f}/3 | {'高' if result.leverage_score >= 2 else '低'} |")
        lines.append(f"| 时效性 | {result.timing_score:.1f}/3 | {'好时机' if result.timing_score >= 2 else '需观察'} |")
        lines.append(f"| 付费意愿 | {result.payment_score:.1f}/3 | {'明确' if result.payment_score >= 2 else '不确定'} |")
        lines.append(f"| **总分** | **{result.total_score:.1f}** | {'立即行动' if result.action == 'immediate' else '验证原型'} |")
        lines.append("")
        
        if signal.source == "github":
            lines.append(f"⭐ Stars: {signal.extra.get('total_stars', 0)} (今日 +{signal.extra.get('today_stars', 0)})")
            lines.append("")
    
    lines.append("---")
    lines.append(f"*生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    lines.append("")
    
    return "\n".join(lines)


if __name__ == "__main__":
    main()
