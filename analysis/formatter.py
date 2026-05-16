from datetime import datetime
from typing import List, Dict
from sources.newspapers.base import Article
from .entity_extractor import extract_all_entities, format_entities_markdown
from .topic_classifier import classify_article, format_topics_markdown
from .ai_insights import is_valuable_article, analyze_arbitrage_perspective, format_insights_markdown
from .signal_analyzer import analyze_signals, format_signals_markdown, format_reverse_questions_markdown

def generate_source_report(source_name: str, articles: List[Article]) -> str:
    """生成单个来源的Markdown报告"""
    today = datetime.now().strftime("%Y年%m月%d日")
    
    lines = []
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
            
            # 添加信号指纹（逆向分析）
            signal_result = analyze_signals(
                article.title,
                article.content or article.summary or ""
            )
            if signal_result["signal_count"] > 0:
                lines.append("")
                lines.append('> [!warning]- 🧩 逆向信号 #信号分析')
                signal_md = format_signals_markdown(signal_result["signals"])
                lines.append('> ' + signal_md)
                lines.append('> ')
                if signal_result["questions"]:
                    for q in signal_result["questions"]:
                        lines.append('> - ' + q)
                lines.append("")

            # 添加套利视角字段（AI生成或留空）
            lines.append("")
            lines.append("> [!tip]- 🔍 套利视角 #套利视角")
            
            if article.ai_insights and "error" not in article.ai_insights:
                # 使用AI生成的内容
                insights_text = format_insights_markdown(article.ai_insights)
                for line in insights_text.split("\n"):
                    if line.strip():
                        lines.append(f"> {line}")
            else:
                # 显示默认模板
                lines.append("> **谁在抱怨？**")
                lines.append("> （填写）")
                lines.append("> ")
                lines.append("> **真实成本被隐藏了什么？**")
                lines.append("> （填写）")
                lines.append("> ")
                lines.append("> **小玩家能做什么？**")
                lines.append("> （填写）")
                lines.append("> ")
                lines.append("> **反面解读：**")
                lines.append("> （填写相反观点）")
            lines.append("")
            
            lines.append("")
    
    lines.append("---")
    lines.append(f"*生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    lines.append("")
    
    return "\n".join(lines)


def save_source_report(source_name: str, content: str, output_dir: str) -> str:
    """保存单个来源的报告到文件（每个报纸一个文件夹）"""
    import os
    
    today = datetime.now().strftime("%Y-%m-%d")
    # 将来源名称中的特殊字符替换为下划线
    safe_name = "".join(c if c.isalnum() else "_" for c in source_name)
    
    # 创建报纸专属文件夹
    source_dir = os.path.join(output_dir, safe_name)
    os.makedirs(source_dir, exist_ok=True)
    
    # 文件名为日期.md
    filename = f"{today}.md"
    filepath = os.path.join(source_dir, filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    
    return filepath
