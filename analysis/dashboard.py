"""仪表盘生成器 - 中文界面，白色背景"""

import os
import json
from datetime import datetime
import config


def print_dashboard(all_signals: dict, all_articles: dict, ai_signals: list, opportunities: list):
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
                 newspaper_stats: dict, signal_stats: dict):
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
    history.append({
        "date": today,
        "articles": art_total,
        "signals": sig_total,
        "ai": ai_count,
        "opportunities": opp_count,
        "newspapers": newspaper_stats,
        "sources": signal_stats,
    })
    history = history[-30:]

    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

    return history


def generate_dashboard(all_signals: dict, all_articles: dict, ai_signals: list, opportunities: list):
    """生成中文白色主题HTML仪表盘"""
    os.makedirs(config.AI_NEWS_OUTPUT_DIR, exist_ok=True)

    sig_total = sum(len(s) for s in all_signals.values())
    art_total = sum(len(a) for a in all_articles.values())
    ai_count = len(ai_signals)
    opp_count = len(opportunities)
    newspaper_stats = {name: len(arts) for name, arts in all_articles.items()}
    signal_stats = {name: len(sigs) for name, sigs in all_signals.items()}
    now = datetime.now().strftime("%Y年%m月%d日 %H:%M")

    history = save_history(art_total, sig_total, ai_count, opp_count, newspaper_stats, signal_stats)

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
                <div class="number">{art_total}</div>
                <div class="label">报纸文章</div>
            </div>
            <div class="stat-card">
                <div class="number">{sig_total}</div>
                <div class="label">信号数量</div>
            </div>
            <div class="stat-card">
                <div class="number">{ai_count}</div>
                <div class="label">AI资讯</div>
            </div>
            <div class="stat-card">
                <div class="number">{opp_count}</div>
                <div class="label">高价值机会</div>
            </div>
        </div>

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
