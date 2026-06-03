from datetime import datetime
from typing import List, Dict
from sources.newspapers.base import Article
from .entity_extractor import extract_all_entities, format_entities_markdown
from .topic_classifier import classify_article, format_topics_markdown
from .ai_insights import is_valuable_article, analyze_arbitrage_perspective, format_insights_markdown

def generate_source_report(source_name: str, articles: List[Article]) -> str:
    """生成单个来源的Markdown报告"""
    today = datetime.now().strftime("%Y年%m月%d日")
    today_iso = datetime.now().strftime("%Y-%m-%d")
    
    lines = []
    # Dataview frontmatter
    lines.append("---")
    lines.append(f"title: \"{source_name} - {today}\"")
    lines.append(f"date: {today_iso}")
    lines.append(f"source: \"{source_name}\"")
    lines.append(f"type: newspaper")
    lines.append(f"article_count: {len(articles)}")
    lines.append(f"tags: [newspaper, {source_name}]")
    lines.append("---")
    lines.append("")
    lines.append(f"# 📰 {source_name} - {today}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # 按分类分组
    by_category = {}
    for article in articles:
        cat = article.category or "综合"
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(article)
    
    for category, cat_articles in by_category.items():
        if len(by_category) > 1:
            lines.append(f"### {category}")
            lines.append("")
        
        for i, article in enumerate(cat_articles, 1):
            lines.append(f"**{i}. [{article.title}]({article.url})**")
            
            # 显示摘要
            if article.summary:
                lines.append(f"> {article.summary}")
            
            # 如果有完整内容，使用Obsidian callout语法（支持折叠）
            if article.content:
                lines.append("")
                lines.append("> [!note]- 📖 点击展开完整内容")
                # 将内容分段显示
                content_paragraphs = article.content.split('\n')
                for para in content_paragraphs:
                    para = para.strip()
                    if para:
                        lines.append(f"> {para}")
                lines.append("")
            
            # 提取并显示相关实体
            entities = extract_all_entities(article.title, article.content or article.summary or "")
            entity_markdown = format_entities_markdown(entities)
            if entity_markdown:
                lines.append("")
                lines.append("> [!abstract]- 📌 相关实体")
                for line in entity_markdown.split("\n"):
                    if line.strip():
                        lines.append(f"> {line}")
                lines.append("")
            
            # 添加主题分类
            topics = classify_article(article.title, article.content or article.summary or "")
            topic_markdown = format_topics_markdown(topics)
            if topic_markdown:
                lines.append(f"> {topic_markdown}")
                lines.append("")

            # 高价值文章：AI三角色分析 + 套利评分
            if article.ai_insights and "error" not in article.ai_insights:
                insights = article.ai_insights
                score = insights.get("opportunity_score", 0)
                level = insights.get("opportunity_level", "未知")
                score_emoji = "🔥" if score >= 7 else "💡" if score >= 5 else "📡" if score >= 2 else "⚪"

                lines.append("")
                lines.append(f"> [!tip]- {score_emoji} AI套利分析 ({score}/10 {level})")

                # 三角色分析
                for role_key, role_label in [
                    ("official_reader", "🏛️ 官方解读者"),
                    ("skeptic", "🔍 民间质疑者"),
                    ("market_analyst", "💰 市场分析师")
                ]:
                    role_text = insights.get(role_key, "")
                    if role_text:
                        lines.append(f"> **{role_label}**")
                        lines.append(f"> {role_text}")
                        lines.append(">")

                # 行动建议
                action = insights.get("action_suggestion", "")
                if action:
                    lines.append(f"> **行动建议：** {action}")

                lines.append("")
            
            lines.append("")
    
    lines.append("---")
    lines.append(f"*生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    lines.append("")
    
    return "\n".join(lines)


def save_source_report(source_name: str, content: str, output_dir: str) -> str:
    """保存单个来源的报告到文件（每个报纸一个文件夹）"""
    import os
    import re

    today = datetime.now().strftime("%Y-%m-%d")
    # 只替换文件系统不安全的字符，保留中文
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', source_name)

    # 创建报纸专属文件夹
    source_dir = os.path.join(output_dir, safe_name)
    os.makedirs(source_dir, exist_ok=True)

    # 文件名为日期.md
    filename = f"{today}.md"
    filepath = os.path.join(source_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return filepath
