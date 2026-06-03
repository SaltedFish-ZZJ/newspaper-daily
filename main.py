#!/usr/bin/env python3
"""
newspaper-daily: 新闻日报抓取工具
自动抓取人民日报、北京日报、中国教育报的最新新闻，生成Markdown格式日报
"""

import sys
import os
from datetime import datetime

# 确保可以导入项目模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入新的模块结构
from sources.newspapers import ALL_NEWSPAPER_SCRAPERS
from sources.newspapers.people_epaper import PeopleEpaperScraper
from analysis.formatter import generate_source_report, save_source_report
from analysis.entity_extractor import extract_all_entities
from analysis.entity_index import EntityIndex
from analysis.topic_classifier import TopicIndex
from analysis.ai_insights import batch_analyze_articles, format_insights_markdown
from analysis.dedup import load_dedup_history, save_dedup_history, dedup_articles
import config


def main():
    print("=" * 50)
    print("Newspaper-daily 新闻日报抓取工具")
    print("=" * 50)
    print()
    
    # 检查命令行参数
    mode = "all"  # 默认运行所有
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
    
    if mode == "epaper":
        print("模式: 人民日报电子报（要闻+科技筛选）")
        scrapers_to_run = [PeopleEpaperScraper]
    elif mode == "all":
        print("模式: 所有报纸")
        scrapers_to_run = ALL_NEWSPAPER_SCRAPERS
    else:
        print(f"未知模式: {mode}")
        print("用法:")
        print("  python main.py          # 运行所有抓取器")
        print("  python main.py epaper   # 只运行人民日报电子报")
        print("  python main.py all      # 运行所有抓取器")
        return None
    
    print()
    
    # 加载跨天去重历史
    dedup_history = load_dedup_history()

    # 存储各来源的文章
    all_articles = {}
    total_new = 0
    total_dup = 0

    # 运行选定的抓取器
    for ScraperClass in scrapers_to_run:
        scraper = ScraperClass()
        print(f"\n正在抓取: {scraper.name}")
        print("-" * 30)

        try:
            articles = scraper.scrape()
            # 单次运行内按标题去重
            seen_titles = set()
            unique_articles = []
            for article in articles:
                if article.title not in seen_titles:
                    seen_titles.add(article.title)
                    unique_articles.append(article)

            # 跨天去重
            deduped, new_count, dup_count = dedup_articles(unique_articles, dedup_history)
            all_articles[scraper.name] = deduped
            total_new += new_count
            total_dup += dup_count

            if dup_count > 0:
                print(f"✓ {scraper.name}: {new_count} 篇新文章, {dup_count} 篇重复跳过 (原始 {len(articles)})")
            else:
                print(f"✓ {scraper.name}: {new_count} 篇新文章")
        except Exception as e:
            print(f"✗ {scraper.name} 抓取失败: {e}")
            all_articles[scraper.name] = []

    print(f"\n📊 跨天去重: 共 {total_new} 篇新文章, {total_dup} 篇重复跳过")

    # AI分析高价值文章（生成套利视角）
    print("\n" + "=" * 50)
    print("正在AI分析高价值文章...")
    
    for source_name, articles in all_articles.items():
        if not articles:
            continue
        
        print(f"\n[{source_name}] AI分析中...")
        ai_results = batch_analyze_articles(articles, max_per_source=5, source_name=source_name)
        
        # 将AI分析结果附加到文章对象
        for i, insights in ai_results.items():
            articles[i].ai_insights = insights
    
    # 生成日报（每个来源单独一个文件）
    print("\n" + "=" * 50)
    print("正在生成日报...")
    
    saved_files = []
    for source_name, articles in all_articles.items():
        if not articles:
            continue
        
        # 生成单个来源的报告
        report = generate_source_report(source_name, articles)
        
        # 保存到文件
        filepath = save_source_report(source_name, report, config.NEWS_OUTPUT_DIR)
        saved_files.append((source_name, filepath))
        print(f"✓ {source_name}: {filepath}")
    
    # 生成实体索引页面
    print("\n" + "=" * 50)
    print("正在生成实体索引...")
    
    entity_index = EntityIndex(config.NEWS_OUTPUT_DIR)
    today = datetime.now().strftime("%Y-%m-%d")
    
    for source_name, articles in all_articles.items():
        for article in articles:
            # 提取实体
            text = article.title + " " + (article.content or article.summary or "")
            entities = extract_all_entities(article.title, text)
            
            # 文章信息
            article_info = {
                "source": source_name,
                "title": article.title,
                "url": article.url,
                "date": today
            }
            
            # 添加到索引
            entity_index.add_article_entities(article_info, entities)
    
    # 保存实体页面
    entity_files = entity_index.save_all_entity_pages()
    index_file = entity_index.save_index_page()
    
    print(f"✓ 生成了 {len(entity_files)} 个实体页面")
    print(f"✓ 实体索引: {index_file}")
    
    # 生成主题索引页面
    print("\n" + "=" * 50)
    print("正在生成主题索引...")
    
    topic_index = TopicIndex(config.NEWS_OUTPUT_DIR)
    
    for source_name, articles in all_articles.items():
        for article in articles:
            # 提取主题
            from analysis.topic_classifier import classify_article
            topics = classify_article(article.title, article.content or article.summary or "")
            
            if topics:
                # 文章信息
                article_info = {
                    "source": source_name,
                    "title": article.title,
                    "url": article.url,
                    "date": today
                }
                
                # 添加到索引
                topic_index.add_article(article_info, topics)
    
    # 保存主题页面
    topic_files = topic_index.save_topic_pages()
    topic_index_file = topic_index.save_topic_index()
    
    print(f"✓ 生成了 {len(topic_files)} 个主题页面")
    print(f"✓ 主题索引: {topic_index_file}")
    
    # 保存高价值文章到独立文件夹
    print("\n" + "=" * 50)
    print("正在保存高价值文章...")
    
    high_value_dir = os.path.join(config.NEWS_OUTPUT_DIR, "高价值文章")
    today = datetime.now().strftime("%Y-%m-%d")
    min_score = 5  # 5分及以上算高价值
    high_value_articles = []
    
    for source_name, articles in all_articles.items():
        for article in articles:
            if article.ai_insights and "error" not in article.ai_insights:
                score = article.ai_insights.get("opportunity_score", 0)
                if score >= min_score:
                    high_value_articles.append((source_name, article, score))
    
    # 按分数排序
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
            hv_lines.append(f"> **官方解读：** {insights.get('official_reader', '未分析')}")
            hv_lines.append(f"> **民间质疑：** {insights.get('skeptic', '未分析')}")
            hv_lines.append(f"> **市场机会：** {insights.get('market_analyst', '未分析')}")
            hv_lines.append(f"> **行动建议：** {insights.get('action_suggestion', '未分析')}")
            hv_lines.append("")
            
            # 显示文章摘要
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
        
        print(f"✓ 高价值文章: {hv_path} ({len(high_value_articles)} 篇)")
        for source_name, article, score in high_value_articles:
            print(f"   [{score}/10] {source_name} - {article.title[:30]}...")
    else:
        print("  本次没有高价值文章")
    
    # 保存去重历史
    save_dedup_history(dedup_history)
    print(f"\n💾 去重历史已保存 (共 {len(dedup_history.get('urls', {}))} 条URL, {len(dedup_history.get('title_hashes', {}))} 条标题)")

    print("\n" + "=" * 50)
    print(f"\n✅ 所有文件已保存到: {config.NEWS_OUTPUT_DIR}")
    
    # 统计
    total = sum(len(articles) for articles in all_articles.values())
    print(f"\n📊 统计: 共抓取 {total} 篇文章")
    for source, articles in all_articles.items():
        print(f"   - {source}: {len(articles)} 篇")
    
    return saved_files


if __name__ == "__main__":
    main()
