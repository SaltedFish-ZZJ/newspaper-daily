"""仪表盘生成器 - 中文界面，白色背景"""

import os
import json
from datetime import datetime, timedelta
from collections import Counter
import config

try:
    import jieba
    HAS_JIEBA = True
except ImportError:
    HAS_JIEBA = False

STOPWORDS = set([
    # 常见中文虚词
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个",
    "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好",
    "自己", "这", "他", "她", "它", "们", "那", "被", "从", "把", "让", "用", "对",
    "等", "而", "中", "与", "为", "已", "将", "可", "之", "还", "没", "什么", "被",
    "个", "来", "以", "于", "及", "其", "但", "如", "更", "所", "能", "做", "因为",
    "所以", "这个", "那个", "什么", "怎么", "为什么", "可以", "已经", "还是", "或者",
    "如果", "虽然", "但是", "然而", "不过", "而且", "并且", "或者", "还是", "不是",
    "就是", "只是", "而是", "又有", "还有", "也有", "以及", "通过", "进行", "开展",
    "加强", "推动", "促进", "实现", "坚持", "围绕", "深入", "全面", "进一步",
    "相关", "目前", "当前", "近日", "今年", "以来", "记者", "本报", "编辑",
    # 常见英文虚词
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
    "been", "being", "have", "has", "had", "having", "does", "did", "will", "would",
    "could", "should", "may", "might", "can", "shall", "not", "but", "what", "which",
    "who", "when", "where", "how", "all", "each", "every", "both", "few", "more",
    "most", "other", "some", "such", "than", "too", "very", "just", "about", "above",
    "after", "before", "between", "into", "through", "during", "out", "off", "over",
    "under", "again", "further", "then", "once", "here", "there", "these", "those",
    "its", "new", "said", "also", "one", "two", "per", "use", "used", "using", "based",
    "your", "you", "their", "they", "our", "she", "him", "his", "her", "get", "got",
    # 网页/HTML噪声
    "https", "http", "www", "com", "org", "net", "html", "php", "asp", "jsp",
    "URL", "url", "href", "src", "alt", "div", "span", "class", "style", "script",
    "Article", "article", "Comment", "Comments", "comment", "comments",
    "Points", "points", "point", "item", "id", "ycombinator", "news",
    "Click", "click", "Read", "read", "more", "Share", "share",
    "Tweet", "tweet", "Post", "post", "Reply", "reply",
    # 数字年份（单独出现时无意义）
    "2026", "2025", "2024", "2023",
    # 来源名（不应作为关键词）
    "人民日报", "北京日报", "南方周末", "中国青年报", "工人日报", "求是",
    "中国教育报", "参考消息", "GitHub", "Hacker", "OpenAI",
    "少数派", "钛媒体",
    # 点击编辑等页面元素
    "点击编辑", "查看全文", "阅读原文", "了解更多", "返回首页",
])


def print_dashboard(all_signals: dict, all_articles: dict, ai_signals: list, opportunities: list,
                     source_health: dict = None):
    """终端仪表盘输出"""
    sig_total = sum(len(s) for s in all_signals.values())
    art_total = sum(len(a) for a in all_articles.values())
    ai_count = len(ai_signals)
    opp_count = len(opportunities)

    print()
    print("+" + "=" * 56 + "+")
    print("|{:^56}|".format("每 日 总 览"))
    print("+" + "=" * 56 + "+")
    print("|  报纸文章: {:<43}|".format(art_total))
    print("|  信号数量: {:<43}|".format(sig_total))
    print("|  AI资讯:   {:<43}|".format(ai_count))
    print("|  高价值机会: {:<41}|".format(opp_count))
    print("+" + "=" * 56 + "+")

    # 来源健康度
    if source_health:
        print("|{:^56}|".format("来源健康度"))
        print("+" + "-" * 56 + "+")
        for name, info in sorted(source_health.items()):
            status = info.get("status", "unknown")
            count = info.get("count", 0)
            if status == "ok":
                icon = "OK"
            elif status == "empty":
                icon = "空"
            elif status == "fail":
                icon = "!!"
            else:
                icon = "??"
            print("|  [{:<2}] {:<14} {:<3}条{:<27}|".format(icon, name, count, ""))
        print("+" + "-" * 56 + "+")

    print("|{:^56}|".format("报纸来源"))
    print("+" + "-" * 56 + "+")
    for name, articles in all_articles.items():
        count = len(articles)
        bar = "#" * min(count, 30)
        print("|  {:<14} {:<3} {:<35}|".format(name, count, bar))
    print("+" + "-" * 56 + "+")
    print("|{:^56}|".format("信号来源"))
    print("+" + "-" * 56 + "+")
    for name, sigs in sorted(all_signals.items(), key=lambda x: -len(x[1])):
        count = len(sigs)
        bar = "#" * min(count, 30)
        print("|  {:<14} {:<3} {:<35}|".format(name, count, bar))
    print("+" + "=" * 56 + "+")
    print()


def save_history(art_total: int, sig_total: int, ai_count: int, opp_count: int,
                 newspaper_stats: dict, signal_stats: dict,
                 source_health: dict = None, keywords: list = None):
    """保存历史数据"""
    history_file = os.path.join(config.DASHBOARD_DIR, "history.json")
    today = datetime.now().strftime("%Y-%m-%d")

    history = []
    if os.path.exists(history_file):
        try:
            with open(history_file, "r", encoding="utf-8") as f:
                history = json.load(f)
        except:
            history = []

    history = [h for h in history if h.get("date") != today]
    entry = {
        "date": today,
        "articles": art_total,
        "signals": sig_total,
        "ai": ai_count,
        "opportunities": opp_count,
        "newspapers": newspaper_stats,
        "sources": signal_stats,
    }
    if source_health:
        entry["health"] = source_health
    if keywords:
        entry["keywords"] = keywords[:20]
    history.append(entry)
    history = history[-30:]

    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

    return history


def _is_valid_keyword(word: str) -> bool:
    """判断一个词是否适合作为关键词"""
    if len(word) < 2:
        return False
    if word in STOPWORDS:
        return False
    # 纯数字
    if word.isdigit():
        return False
    # 含http/www的URL片段
    if "http" in word.lower() or "www" in word.lower():
        return False
    # 纯标点或特殊符号
    if all(not c.isalnum() for c in word):
        return False
    # 常见HTML残留
    if any(x in word.lower() for x in ["href=", "src=", "class=", "<", ">"]):
        return False
    return True


def extract_keywords(all_articles: dict, all_signals: dict, top_n: int = 30) -> list:
    """从标题和摘要中提取高频关键词"""
    if not HAS_JIEBA:
        return []

    texts = []
    for arts in all_articles.values():
        for art in arts:
            texts.append(art.title)
            if hasattr(art, "summary") and art.summary:
                texts.append(art.summary[:200])
    for sigs in all_signals.values():
        for sig in sigs:
            texts.append(sig.title)
            if hasattr(sig, "description") and sig.description:
                texts.append(sig.description[:200])

    words = []
    for text in texts:
        words.extend([w for w in jieba.cut(text) if _is_valid_keyword(w)])

    return Counter(words).most_common(top_n)


def get_yesterday_comparison(history: list, today_stats: dict) -> dict:
    """计算与昨天的对比"""
    if len(history) < 2:
        return None
    yesterday = history[-2]
    result = {}
    for key in ["articles", "signals", "ai", "opportunities"]:
        today_val = today_stats.get(key, 0)
        yest_val = yesterday.get(key, 0)
        diff = today_val - yest_val
        pct = round(diff / yest_val * 100, 1) if yest_val > 0 else (100.0 if today_val > 0 else 0.0)
        result[key] = {"today": today_val, "yesterday": yest_val, "diff": diff, "pct": pct}
    return result


def get_weekly_summary(history: list) -> dict:
    """汇总本周数据（周一到今天）"""
    today = datetime.now()
    monday = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")
    week_data = [h for h in history if h.get("date", "") >= monday]
    if not week_data:
        return None
    days = len(week_data)
    result = {
        "days": days,
        "articles": sum(h.get("articles", 0) for h in week_data),
        "signals": sum(h.get("signals", 0) for h in week_data),
        "ai": sum(h.get("ai", 0) for h in week_data),
        "opportunities": sum(h.get("opportunities", 0) for h in week_data),
    }
    result["avg_articles"] = round(result["articles"] / days, 1) if days else 0
    result["avg_signals"] = round(result["signals"] / days, 1) if days else 0
    return result


def generate_dashboard(all_signals: dict, all_articles: dict, ai_signals: list, opportunities: list,
                       source_health: dict = None, top_items: list = None):
    """生成中文白色主题HTML仪表盘（增强版）"""
    os.makedirs(config.AI_NEWS_OUTPUT_DIR, exist_ok=True)

    sig_total = sum(len(s) for s in all_signals.values())
    art_total = sum(len(a) for a in all_articles.values())
    ai_count = len(ai_signals)
    opp_count = len(opportunities)
    newspaper_stats = {name: len(arts) for name, arts in all_articles.items()}
    signal_stats = {name: len(sigs) for name, sigs in all_signals.items()}
    now = datetime.now().strftime("%Y年%m月%d日 %H:%M")

    # 提取关键词
    keywords = extract_keywords(all_articles, all_signals)
    keyword_list_for_history = [(w, c) for w, c in keywords[:20]]

    history = save_history(art_total, sig_total, ai_count, opp_count,
                           newspaper_stats, signal_stats,
                           source_health=source_health, keywords=keyword_list_for_history)

    # 对比昨天
    today_stats = {"articles": art_total, "signals": sig_total, "ai": ai_count, "opportunities": opp_count}
    comparison = get_yesterday_comparison(history, today_stats)

    # 本周累计
    weekly = get_weekly_summary(history)

    # 图表数据
    dates = [h["date"] for h in history]
    articles_hist = [h.get("articles", 0) for h in history]
    signals_hist = [h.get("signals", 0) for h in history]
    ai_hist = [h.get("ai", 0) for h in history]

    # 饼图数据
    np_labels = list(newspaper_stats.keys())
    np_values = list(newspaper_stats.values())
    sig_labels = list(signal_stats.keys())
    sig_values = list(signal_stats.values())

    # --- 对比昨天的涨跌箭头 ---
    def trend_arrow(key):
        if not comparison:
            return ""
        d = comparison.get(key, {})
        diff = d.get("diff", 0)
        pct = d.get("pct", 0)
        if diff > 0:
            return f'<span class="trend-up">↑{diff} ({pct:+.1f}%)</span>'
        elif diff < 0:
            return f'<span class="trend-down">↓{abs(diff)} ({pct:+.1f}%)</span>'
        else:
            return '<span class="trend-flat">→ 0</span>'

    # --- 本周累计卡片 ---
    weekly_html = ""
    if weekly:
        weekly_html = f"""
        <div class="weekly-row">
            <div class="weekly-card">
                <div class="weekly-num">{weekly['articles']}</div>
                <div class="weekly-label">本周报纸</div>
                <div class="weekly-avg">日均 {weekly['avg_articles']}</div>
            </div>
            <div class="weekly-card">
                <div class="weekly-num">{weekly['signals']}</div>
                <div class="weekly-label">本周信号</div>
                <div class="weekly-avg">日均 {weekly['avg_signals']}</div>
            </div>
            <div class="weekly-card">
                <div class="weekly-num">{weekly['ai']}</div>
                <div class="weekly-label">本周AI资讯</div>
                <div class="weekly-avg"></div>
            </div>
            <div class="weekly-card">
                <div class="weekly-num">{weekly['opportunities']}</div>
                <div class="weekly-label">本周机会</div>
                <div class="weekly-avg">{weekly['days']}天</div>
            </div>
        </div>"""

    # --- Top5 高价值文章 ---
    top5_html = ""
    if top_items:
        for i, item in enumerate(top_items[:5], 1):
            score = item.get("score", 0)
            item_type = item.get("type", "")
            type_class = "type-newspaper" if item_type == "报纸" else "type-signal"
            top5_html += f"""
            <div class="top5-item">
                <span class="top5-rank">#{i}</span>
                <div class="top5-content">
                    <a href="{item.get('url', '#')}" target="_blank">{item['title']}</a>
                    <div class="top5-meta">
                        <span class="source-badge">{item.get('source', '')}</span>
                        <span class="type-badge {type_class}">{item_type}</span>
                        <span class="top5-score">{score:.1f}分</span>
                    </div>
                </div>
            </div>"""
    if not top5_html:
        top5_html = '<div class="empty">暂无高价值文章</div>'

    # --- 来源健康度 ---
    health_html = ""
    if source_health:
        for name, info in sorted(source_health.items()):
            status = info.get("status", "unknown")
            count = info.get("count", 0)
            error = info.get("error", "")
            if status == "ok":
                badge = '<span class="health-ok">● 正常</span>'
            elif status == "empty":
                badge = '<span class="health-empty">○ 空</span>'
            elif status == "fail":
                badge = '<span class="health-fail">✕ 失败</span>'
            else:
                badge = '<span class="health-unknown">? 未知</span>'
            error_tip = f' title="{error}"' if error else ""
            health_html += f"""
            <div class="health-row"{error_tip}>
                <span class="health-name">{name}</span>
                {badge}
                <span class="health-count">{count}条</span>
            </div>"""
    if not health_html:
        health_html = '<div class="empty">暂无健康度数据</div>'

    # --- 关键词云 ---
    kw_html = ""
    if keywords:
        max_count = keywords[0][1] if keywords else 1
        for word, count in keywords:
            # 3级字号
            ratio = count / max_count
            if ratio > 0.6:
                size_class = "kw-large"
            elif ratio > 0.3:
                size_class = "kw-medium"
            else:
                size_class = "kw-small"
            kw_html += f'<span class="kw-tag {size_class}">{word}<sub>{count}</sub></span> '
    if not kw_html:
        kw_html = '<div class="empty">暂无关键词数据</div>'

    # 报纸文章列表
    articles_html = ""
    for name, arts in all_articles.items():
        if not arts:
            continue
        articles_html += f'<div class="source-group"><h4>{name} ({len(arts)}篇)</h4>'
        for art in arts[:5]:
            url = art.url if hasattr(art, "url") else "#"
            title = art.title if hasattr(art, "title") else str(art)
            summary = ""
            if hasattr(art, "summary") and art.summary:
                summary = art.summary[:100]
            articles_html += f"""
            <div class="article-item">
                <a href="{url}" target="_blank">{title}</a>
                <span class="article-desc">{summary}</span>
            </div>"""
        if len(arts) > 5:
            articles_html += f'<div class="more">还有 {len(arts) - 5} 篇...</div>'
        articles_html += '</div>'

    # AI信号列表
    ai_html = ""
    for sig in ai_signals[:15]:
        tags = " ".join([f'<span class="tag">#{t}</span>' for t in sig.tags[:3]])
        ai_html += f"""
        <div class="signal-item">
            <div class="signal-meta"><span class="source-badge">{sig.source}</span>{tags}</div>
            <a href="{sig.url}" target="_blank">{sig.title}</a>
            <div class="signal-desc">{sig.description[:100]}...</div>
        </div>"""

    # 机会列表
    opp_html = ""
    for opp in opportunities[:10]:
        sig = opp["signal"]
        result = opp["result"]
        score = result.total_score
        action = "立即行动" if result.action == "immediate" else "验证原型"
        opp_html += f"""
        <div class="signal-item">
            <div class="signal-meta"><span class="source-badge">{sig.source}</span></div>
            <a href="{sig.url}" target="_blank">{sig.title}</a>
            <div class="opp-score">
                <span class="score-num">{score:.1f}</span>
                <span class="score-label">/ 10</span>
                <span class="action-badge">{action}</span>
            </div>
        </div>"""

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>信息日报总览</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {{
            --primary: #1a73e8;
            --primary-light: #e8f0fe;
            --bg: #ffffff;
            --bg-card: #ffffff;
            --border: #e0e0e0;
            --text: #202124;
            --text2: #5f6368;
            --accent1: #1a73e8;
            --accent2: #ea4335;
            --accent3: #34a853;
            --accent4: #fbbc04;
            --shadow: 0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.06);
            --shadow-hover: 0 4px 12px rgba(0,0,0,0.12);
        }}
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            background: #f5f5f5;
            color: var(--text);
            font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Helvetica Neue", sans-serif;
            padding: 24px;
            min-height: 100vh;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}

        /* Header */
        .header {{
            background: var(--bg);
            border-radius: 12px;
            padding: 24px 32px;
            margin-bottom: 24px;
            box-shadow: var(--shadow);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .header h1 {{
            font-size: 24px;
            font-weight: 600;
            color: var(--text);
        }}
        .header h1 span {{ color: var(--primary); }}
        .header .meta {{ color: var(--text2); font-size: 14px; }}

        /* Stats Row */
        .stats-row {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            margin-bottom: 24px;
        }}
        .stat-card {{
            background: var(--bg);
            border-radius: 12px;
            padding: 20px 24px;
            box-shadow: var(--shadow);
            transition: box-shadow 0.2s;
        }}
        .stat-card:hover {{ box-shadow: var(--shadow-hover); }}
        .stat-card .number {{
            font-size: 32px;
            font-weight: 700;
            line-height: 1.2;
        }}
        .stat-card .label {{ color: var(--text2); font-size: 14px; margin-top: 4px; }}
        .stat-card:nth-child(1) .number {{ color: var(--accent1); }}
        .stat-card:nth-child(2) .number {{ color: var(--accent3); }}
        .stat-card:nth-child(3) .number {{ color: var(--accent2); }}
        .stat-card:nth-child(4) .number {{ color: var(--accent4); }}

        /* Charts */
        .chart-row {{
            display: grid;
            grid-template-columns: 2fr 1fr 1fr;
            gap: 16px;
            margin-bottom: 24px;
        }}
        .chart-box {{
            background: var(--bg);
            border-radius: 12px;
            padding: 20px;
            box-shadow: var(--shadow);
        }}
        .chart-box h3 {{
            font-size: 16px;
            font-weight: 600;
            margin-bottom: 16px;
            color: var(--text);
        }}
        .chart-box canvas {{ max-height: 250px; }}

        /* Content Sections */
        .grid-2 {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 24px;
            margin-bottom: 24px;
        }}
        .section {{
            background: var(--bg);
            border-radius: 12px;
            padding: 24px;
            box-shadow: var(--shadow);
        }}
        .section h2 {{
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 16px;
            padding-bottom: 12px;
            border-bottom: 2px solid var(--primary-light);
            color: var(--text);
        }}
        .section h2 .count {{
            font-size: 14px;
            font-weight: 400;
            color: var(--text2);
            margin-left: 8px;
        }}

        /* Source Groups */
        .source-group {{ margin-bottom: 16px; }}
        .source-group h4 {{
            font-size: 14px;
            font-weight: 600;
            color: var(--primary);
            margin-bottom: 8px;
            padding: 4px 10px;
            background: var(--primary-light);
            border-radius: 6px;
            display: inline-block;
        }}
        .article-item {{
            padding: 8px 0;
            border-bottom: 1px solid #f0f0f0;
        }}
        .article-item a {{
            color: var(--text);
            text-decoration: none;
            font-size: 14px;
            font-weight: 500;
            display: block;
        }}
        .article-item a:hover {{ color: var(--primary); }}
        .article-desc {{
            color: var(--text2);
            font-size: 12px;
            display: block;
            margin-top: 2px;
        }}
        .more {{ color: var(--text2); font-size: 12px; padding: 4px 0; }}

        /* Signal Items */
        .signal-item {{
            padding: 12px 0;
            border-bottom: 1px solid #f0f0f0;
        }}
        .signal-item a {{
            color: var(--text);
            text-decoration: none;
            font-size: 14px;
            font-weight: 500;
            display: block;
            margin-top: 4px;
        }}
        .signal-item a:hover {{ color: var(--primary); }}
        .signal-meta {{ display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }}
        .source-badge {{
            background: var(--primary-light);
            color: var(--primary);
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 500;
        }}
        .tag {{
            background: #f0f0f0;
            color: var(--text2);
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
        }}
        .signal-desc {{
            color: var(--text2);
            font-size: 12px;
            margin-top: 4px;
        }}
        .opp-score {{
            margin-top: 6px;
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        .score-num {{
            font-size: 20px;
            font-weight: 700;
            color: var(--accent3);
        }}
        .score-label {{ color: var(--text2); font-size: 13px; }}
        .action-badge {{
            background: var(--accent3);
            color: white;
            padding: 2px 10px;
            border-radius: 12px;
            font-size: 12px;
        }}

        /* Empty State */
        .empty {{
            color: var(--text2);
            text-align: center;
            padding: 40px;
            font-size: 14px;
        }}

        /* Trend Arrows */
        .trend-up {{ color: var(--accent3); font-size: 12px; font-weight: 600; margin-left: 8px; }}
        .trend-down {{ color: var(--accent2); font-size: 12px; font-weight: 600; margin-left: 8px; }}
        .trend-flat {{ color: var(--text2); font-size: 12px; margin-left: 8px; }}

        /* Weekly Summary */
        .weekly-row {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            margin-bottom: 24px;
        }}
        .weekly-card {{
            background: var(--bg);
            border-radius: 12px;
            padding: 16px 20px;
            box-shadow: var(--shadow);
            text-align: center;
            border-top: 3px solid var(--primary);
        }}
        .weekly-num {{ font-size: 28px; font-weight: 700; color: var(--primary); }}
        .weekly-label {{ color: var(--text2); font-size: 13px; margin-top: 4px; }}
        .weekly-avg {{ color: var(--text2); font-size: 11px; margin-top: 2px; }}

        /* Top5 */
        .top5-item {{
            display: flex;
            align-items: flex-start;
            gap: 12px;
            padding: 12px 0;
            border-bottom: 1px solid #f0f0f0;
        }}
        .top5-item:last-child {{ border-bottom: none; }}
        .top5-rank {{
            font-size: 20px;
            font-weight: 800;
            color: var(--accent4);
            min-width: 32px;
            text-align: center;
            line-height: 1.4;
        }}
        .top5-content {{ flex: 1; }}
        .top5-content a {{
            color: var(--text);
            text-decoration: none;
            font-size: 14px;
            font-weight: 600;
            display: block;
        }}
        .top5-content a:hover {{ color: var(--primary); }}
        .top5-meta {{ display: flex; gap: 6px; align-items: center; margin-top: 6px; }}
        .top5-score {{ font-weight: 700; color: var(--accent3); font-size: 13px; }}
        .type-badge {{
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 500;
        }}
        .type-newspaper {{ background: #e8f0fe; color: #1a73e8; }}
        .type-signal {{ background: #e6f4ea; color: #137333; }}

        /* Health Status */
        .health-row {{
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 6px 0;
            border-bottom: 1px solid #f5f5f5;
            font-size: 13px;
        }}
        .health-row:last-child {{ border-bottom: none; }}
        .health-name {{ min-width: 100px; font-weight: 500; color: var(--text); }}
        .health-count {{ color: var(--text2); font-size: 12px; margin-left: auto; }}
        .health-ok {{ color: var(--accent3); font-weight: 600; }}
        .health-empty {{ color: var(--accent4); font-weight: 600; }}
        .health-fail {{ color: var(--accent2); font-weight: 600; }}
        .health-unknown {{ color: var(--text2); font-weight: 600; }}

        /* Keyword Cloud */
        .kw-cloud {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; padding: 8px 0; }}
        .kw-tag {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 16px;
            background: #f0f4ff;
            color: var(--primary);
            cursor: default;
            transition: background 0.2s;
        }}
        .kw-tag:hover {{ background: var(--primary-light); }}
        .kw-tag sub {{
            font-size: 10px;
            color: var(--text2);
            margin-left: 3px;
            vertical-align: baseline;
        }}
        .kw-large {{ font-size: 18px; font-weight: 700; }}
        .kw-medium {{ font-size: 14px; font-weight: 600; }}
        .kw-small {{ font-size: 12px; font-weight: 400; }}

        /* Full Width Section */
        .full-section {{
            background: var(--bg);
            border-radius: 12px;
            padding: 24px;
            box-shadow: var(--shadow);
            margin-bottom: 24px;
        }}
        .full-section h2 {{
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 16px;
            padding-bottom: 12px;
            border-bottom: 2px solid var(--primary-light);
        }}

        /* Footer */
        .footer {{
            text-align: center;
            color: var(--text2);
            font-size: 12px;
            padding: 16px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div>
                <h1><span>information</span>-daily 信息日报</h1>
                <div class="meta">报纸 + 信号源 + AI资讯 一站式总览</div>
            </div>
            <div class="meta">更新时间: {now}</div>
        </div>

        <div class="stats-row">
            <div class="stat-card">
                <div class="number">{art_total}{trend_arrow("articles")}</div>
                <div class="label">报纸文章</div>
            </div>
            <div class="stat-card">
                <div class="number">{sig_total}{trend_arrow("signals")}</div>
                <div class="label">信号数量</div>
            </div>
            <div class="stat-card">
                <div class="number">{ai_count}{trend_arrow("ai")}</div>
                <div class="label">AI资讯</div>
            </div>
            <div class="stat-card">
                <div class="number">{opp_count}{trend_arrow("opportunities")}</div>
                <div class="label">高价值机会</div>
            </div>
        </div>

        {weekly_html if weekly_html else ""}

        <div class="chart-row">
            <div class="chart-box">
                <h3>每日趋势</h3>
                <canvas id="trendChart"></canvas>
            </div>
            <div class="chart-box">
                <h3>报纸来源</h3>
                <canvas id="npChart"></canvas>
            </div>
            <div class="chart-box">
                <h3>信号来源</h3>
                <canvas id="sigChart"></canvas>
            </div>
        </div>

        <!-- Top5 高价值文章 + 来源健康度 -->
        <div class="grid-2">
            <div class="section">
                <h2>🔥 高价值文章 Top5</h2>
                {top5_html}
            </div>
            <div class="section">
                <h2>📡 来源健康度</h2>
                {health_html}
            </div>
        </div>

        <!-- 关键词云 -->
        <div class="full-section">
            <h2>🏷️ 关键词云</h2>
            <div class="kw-cloud">
                {kw_html}
            </div>
        </div>

        <div class="grid-2">
            <div class="section">
                <h2>报纸文章 <span class="count">{art_total}篇</span></h2>
                {articles_html if articles_html else '<div class="empty">暂无数据</div>'}
            </div>
            <div class="section">
                <h2>AI资讯 <span class="count">{ai_count}条</span></h2>
                {ai_html if ai_html else '<div class="empty">暂无数据</div>'}
            </div>
        </div>

        <div class="full-section">
            <h2>高价值机会 <span class="count">{opp_count}个</span></h2>
            {opp_html if opp_html else '<div class="empty">暂无数据</div>'}
        </div>

        <div class="footer">
            newspaper-daily dashboard | auto-generated
        </div>
    </div>

    <script>
        const chartColors = ['#1a73e8','#34a853','#ea4335','#fbbc04','#9334e6','#ff6d01','#46bdc6','#e91e63','#795548','#607d8b','#00bcd4'];

        new Chart(document.getElementById('trendChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(dates)},
                datasets: [
                    {{ label: '报纸文章', data: {json.dumps(articles_hist)}, borderColor: '#1a73e8', backgroundColor: 'rgba(26,115,232,0.1)', fill: true, tension: 0.4 }},
                    {{ label: '信号', data: {json.dumps(signals_hist)}, borderColor: '#34a853', backgroundColor: 'rgba(52,168,83,0.1)', fill: true, tension: 0.4 }},
                    {{ label: 'AI资讯', data: {json.dumps(ai_hist)}, borderColor: '#ea4335', backgroundColor: 'rgba(234,67,53,0.1)', fill: true, tension: 0.4 }},
                ]
            }},
            options: {{
                responsive: true,
                plugins: {{ legend: {{ position: 'top', labels: {{ usePointStyle: true, padding: 16 }} }} }},
                scales: {{
                    x: {{ grid: {{ display: false }} }},
                    y: {{ beginAtZero: true, grid: {{ color: '#f0f0f0' }} }}
                }}
            }}
        }});

        new Chart(document.getElementById('npChart'), {{
            type: 'doughnut',
            data: {{
                labels: {json.dumps(np_labels)},
                datasets: [{{ data: {json.dumps(np_values)}, backgroundColor: chartColors, borderWidth: 0 }}]
            }},
            options: {{
                responsive: true,
                cutout: '60%',
                plugins: {{ legend: {{ position: 'bottom', labels: {{ usePointStyle: true, padding: 8, font: {{ size: 11 }} }} }} }}
            }}
        }});

        new Chart(document.getElementById('sigChart'), {{
            type: 'doughnut',
            data: {{
                labels: {json.dumps(sig_labels)},
                datasets: [{{ data: {json.dumps(sig_values)}, backgroundColor: chartColors, borderWidth: 0 }}]
            }},
            options: {{
                responsive: true,
                cutout: '60%',
                plugins: {{ legend: {{ position: 'bottom', labels: {{ usePointStyle: true, padding: 8, font: {{ size: 11 }} }} }} }}
            }}
        }});
    </script>
</body>
</html>"""

    filepath = os.path.join(config.DASHBOARD_DIR, "dashboard.html")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    return filepath
