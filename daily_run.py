"""整合运行：报纸 + 信号源 + 仪表盘"""

import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sources.newspapers import ALL_NEWSPAPER_SCRAPERS
from analysis.formatter import generate_source_report, save_source_report
from analysis.ai_insights import batch_analyze_articles
from run_signals import main as run_signals_main
from analysis.dashboard import print_dashboard, generate_dashboard
import config


def update_obsidian_dashboard(all_articles: dict, all_signals: dict, ai_signals: list, opportunities: list):
    """更新Obsidian仪表盘.md"""
    today = datetime.now().strftime("%Y-%m-%d")
    art_total = sum(len(a) for a in all_articles.values())
    sig_total = sum(len(s) for s in all_signals.values())
    ai_count = len(ai_signals)
    opp_count = len(opportunities)

    # 各来源统计
    art_stats = "\n".join([f"| {name} | {len(arts)} |" for name, arts in all_articles.items()])
    sig_stats = "\n".join([f"| {name} | {len(sigs)} |" for name, sigs in all_signals.items()])

    # Top AI信号
    top_ai = ""
    for sig in ai_signals[:5]:
        top_ai += f"- [{sig.title[:50]}]({sig.url}) ({sig.source})\n"

    content = f"""---
title: 信息日报仪表盘
date: {today}
tags: [dashboard, newspaper-daily]
---

# 📊 信息日报仪表盘

> [!tip] 更新时间: {today} · 报纸 + 信号源 + AI资讯

---

## 📈 今日数据

| 类别 | 数量 |
|------|------|
| 报纸文章 | {art_total} |
| 信号数量 | {sig_total} |
| AI资讯 | {ai_count} |
| 高价值机会 | {opp_count} |

---

## 📰 报纸来源

| 来源 | 文章数 |
|------|--------|
{art_stats}

---

## 📡 信号来源

| 来源 | 信号数 |
|------|--------|
{sig_stats}

---

## 🤖 AI资讯 Top 5

{top_ai if top_ai else "暂无数据"}

---

## 📂 数据目录

| 目录 | 路径 |
|------|------|
| 报纸 | `news/` |
| 信号源 | `opportunities/` |
| AI资讯 | `ai_news/signals/` |
| HTML仪表盘 | `Dashboard/dashboard.html` |

---

> [!info] 使用说明
> - 每日运行 `启动日报.bat` 自动更新
> - 安装 Dataview 插件可查看更详细的动态查询
> - HTML仪表盘: [dashboard.html](dashboard.html)

---

*newspaper-daily v1.0*
"""
    filepath = os.path.join(config.DASHBOARD_DIR, "仪表盘.md")
    os.makedirs(config.DASHBOARD_DIR, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    return filepath


def run_newspapers():
    """运行报纸抓取，返回 all_articles 字典"""
    print("=" * 50)
    print("Newspaper scrape + AI analysis")
    print("=" * 50)

    all_articles = {}
    source_health = {}

    for ScraperClass in ALL_NEWSPAPER_SCRAPERS:
        scraper = ScraperClass()
        print(f"\nScraping: {scraper.name}")
        print("-" * 30)

        try:
            articles = scraper.scrape()
            seen_titles = set()
            unique_articles = []
            for article in articles:
                if article.title not in seen_titles:
                    seen_titles.add(article.title)
                    unique_articles.append(article)
            all_articles[scraper.name] = unique_articles
            source_health[scraper.name] = {
                "status": "ok" if unique_articles else "empty",
                "count": len(unique_articles),
                "error": ""
            }
            print(f"  OK {scraper.name}: {len(unique_articles)} articles")
        except Exception as e:
            print(f"  FAIL {scraper.name}: {e}")
            all_articles[scraper.name] = []
            source_health[scraper.name] = {
                "status": "fail",
                "count": 0,
                "error": str(e)[:100]
            }

    # AI analysis
    print("\n" + "=" * 50)
    print("AI analysis...")

    for source_name, articles in all_articles.items():
        if not articles:
            continue
        print(f"\n[{source_name}] AI analyzing...")
        ai_results = batch_analyze_articles(articles, max_per_source=5, source_name=source_name)
        for i, insights in ai_results.items():
            articles[i].ai_insights = insights

    # Save reports
    print("\n" + "=" * 50)
    print("Saving reports...")

    for source_name, articles in all_articles.items():
        if not articles:
            continue
        report = generate_source_report(source_name, articles)
        filepath = save_source_report(source_name, report, config.NEWS_OUTPUT_DIR)
        print(f"  {source_name}: {filepath}")

    # 保存高价值文章
    print("\n" + "=" * 50)
    print("Saving high-value articles...")

    high_value_dir = os.path.join(config.NEWS_OUTPUT_DIR, "高价值文章")
    today = datetime.now().strftime("%Y-%m-%d")
    min_score = 5
    high_value_articles = []

    for source_name, articles in all_articles.items():
        for article in articles:
            if article.ai_insights and "error" not in article.ai_insights:
                score = article.ai_insights.get("opportunity_score", 0)
                if score >= min_score:
                    high_value_articles.append((source_name, article, score))

    high_value_articles.sort(key=lambda x: x[2], reverse=True)

    if high_value_articles:
        hv_lines = []
        hv_lines.append(f"# 🔥 高价值文章 - {today}")
        hv_lines.append("")
        hv_lines.append(f"共 {len(high_value_articles)} 篇文章（评分 >= {min_score}），按分数排序")
        hv_lines.append("")
        hv_lines.append("---")
        hv_lines.append("")

        for source_name, article, score in high_value_articles:
            insights = article.ai_insights
            score_emoji = "🔥" if score >= 7 else "💡"

            hv_lines.append(f"## {score_emoji} [{article.title}]({article.url})")
            hv_lines.append(f"来源：{source_name} | 评分：{score}/10")
            hv_lines.append("")

            # 三角色分析
            if insights.get("official_reader"):
                hv_lines.append(f"> [!tip] 🏛️ 官方解读者")
                hv_lines.append(f"> {insights['official_reader']}")
                hv_lines.append("")
            if insights.get("skeptic"):
                hv_lines.append(f"> [!warning] 🔍 民间质疑者")
                hv_lines.append(f"> {insights['skeptic']}")
                hv_lines.append("")
            if insights.get("market_analyst"):
                hv_lines.append(f"> [!success] 💰 市场分析师")
                hv_lines.append(f"> {insights['market_analyst']}")
                hv_lines.append("")

            # 行动建议
            if insights.get("action_suggestion"):
                hv_lines.append(f"**行动建议:** {insights['action_suggestion']}")
                hv_lines.append("")

            # 文章摘要
            if article.summary:
                hv_lines.append(f"> [!note]- 📖 文章摘要")
                for para in article.summary.split('\n'):
                    para = para.strip()
                    if para:
                        hv_lines.append(f"> {para}")
                hv_lines.append("")
            hv_lines.append("---")
            hv_lines.append("")

        hv_content = "\n".join(hv_lines)
        hv_path = os.path.join(high_value_dir, f"{today}.md")
        os.makedirs(high_value_dir, exist_ok=True)
        with open(hv_path, "w", encoding="utf-8") as f:
            f.write(hv_content)

        print(f"  High-value: {hv_path} ({len(high_value_articles)} articles)")
        for source_name, article, score in high_value_articles:
            print(f"    [{score}/10] {source_name} - {article.title[:30]}...")
    else:
        print("  No high-value articles today")

    # Stats
    total = sum(len(a) for a in all_articles.values())
    print(f"\nTotal: {total} articles")
    for name, arts in all_articles.items():
        print(f"  {name}: {len(arts)}")

    return all_articles, source_health


if __name__ == "__main__":
    today = datetime.now().strftime("%Y-%m-%d %H:%M")
    print()
    print("+" + "=" * 56 + "+")
    print(f"|{'Daily Run':^56}|")
    print(f"|{today:^56}|")
    print("+" + "=" * 56 + "+")
    print()

    # Step 1: newspapers
    all_articles, newspaper_health = run_newspapers()

    # Step 2: signals (pass articles for dashboard)
    print("\n")
    print("+" + "=" * 56 + "+")
    print(f"|{'Signals':^56}|")
    print("+" + "=" * 56 + "+")
    print()

    # Import and run signal logic inline so we can pass all_articles
    from sources.signals import ALL_SIGNAL_SCRAPERS
    from analysis.signal_formatter import generate_signal_report, save_signal_report
    from analysis.filter import OpportunityFilter
    from run_signals import is_ai_related, save_ai_signals, generate_opportunity_report

    all_signals = {}
    signal_health = {}

    for ScraperClass in ALL_SIGNAL_SCRAPERS:
        scraper = ScraperClass()
        print(f"\nScraping: {scraper.name}")
        print("-" * 30)
        try:
            signals = scraper.scrape()
            all_signals[scraper.name] = signals
            signal_health[scraper.name] = {
                "status": "ok" if signals else "empty",
                "count": len(signals),
                "error": ""
            }
            print(f"  OK {scraper.name}: {len(signals)} signals")
        except Exception as e:
            print(f"  FAIL {scraper.name}: {e}")
            all_signals[scraper.name] = []
            signal_health[scraper.name] = {
                "status": "fail",
                "count": 0,
                "error": str(e)[:100]
            }

    # 合并健康度数据
    source_health = {**newspaper_health, **signal_health}

    # Generate reports
    print("\n" + "=" * 50)
    print("Generating reports...")

    for source_name, signals in all_signals.items():
        if not signals:
            continue
        report = generate_signal_report(source_name, signals)
        filepath = save_signal_report(source_name, report, config.OPPORTUNITIES_OUTPUT_DIR)
        print(f"  {source_name}: {filepath}")

    # Opportunity filter
    print("\n" + "=" * 50)
    print("Filtering opportunities...")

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
                if result.action != "ignore":
                    opportunities.append({"signal": signal, "result": result})
            except:
                continue

    if opportunities:
        opp_report = generate_opportunity_report(opportunities)
        today_date = datetime.now().strftime("%Y-%m-%d")
        opp_file = os.path.join(config.OPPORTUNITIES_OUTPUT_DIR, "opportunities_news", f"{today_date}.md")
        os.makedirs(os.path.dirname(opp_file), exist_ok=True)
        with open(opp_file, "w", encoding="utf-8") as f:
            f.write(opp_report)
        print(f"  Opportunities: {opp_file} ({len(opportunities)} items)")

    # AI filter (dedup)
    print("\n" + "=" * 50)
    print("Filtering AI signals...")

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
        print(f"  AI: {ai_file} ({len(ai_signals)} items)")

    # 收集Top5高价值文章
    top_items = []

    # 报纸高价值文章
    high_value_dir = os.path.join(config.NEWS_OUTPUT_DIR, "高价值文章")
    today_date = datetime.now().strftime("%Y-%m-%d")
    min_score = 5
    for source_name, articles in all_articles.items():
        for article in articles:
            if article.ai_insights and "error" not in article.ai_insights:
                score = article.ai_insights.get("opportunity_score", 0)
                if score >= min_score:
                    top_items.append({
                        "title": article.title, "url": article.url,
                        "source": source_name, "score": score, "type": "报纸"
                    })

    # 信号高价值机会
    for opp in opportunities:
        sig = opp["signal"]
        result = opp["result"]
        top_items.append({
            "title": sig.title, "url": sig.url,
            "source": sig.source, "score": result.total_score, "type": "信号"
        })
    top_items.sort(key=lambda x: x.get("score", 0), reverse=True)

    # Dashboard (newspapers + signals combined)
    print("\n" + "=" * 50)
    print("Generating dashboard...")

    print_dashboard(all_signals, all_articles, ai_signals, opportunities, source_health=source_health)
    dashboard_file = generate_dashboard(all_signals, all_articles, ai_signals, opportunities,
                                         source_health=source_health, top_items=top_items)

    # 更新Obsidian仪表盘
    obsidian_file = update_obsidian_dashboard(all_articles, all_signals, ai_signals, opportunities)

    sig_total = sum(len(s) for s in all_signals.values())
    art_total = sum(len(a) for a in all_articles.values())

    print()
    print("+" + "=" * 56 + "+")
    print(f"|{'DONE':^56}|")
    print("+" + "=" * 56 + "+")
    print(f"  Newspapers: {art_total} articles -> {config.NEWS_OUTPUT_DIR}")
    print(f"  Signals:    {sig_total} signals  -> {config.OPPORTUNITIES_OUTPUT_DIR}")
    print(f"  AI:         {len(ai_signals)} items    -> {config.AI_NEWS_OUTPUT_DIR}")
    print(f"  Dashboard:  {dashboard_file}")
    print(f"  Obsidian:   {obsidian_file}")
    print("+" + "=" * 56 + "+")
