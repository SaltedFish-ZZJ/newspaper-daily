"""
信号源 AI 分析模块
对通过初筛的信号做轻量级 AI 机会分析
目标：花最少的 token，给出最直接的行动建议
"""
import os
import requests
import json
import time

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"


def analyze_signal(title: str, description: str = "", source: str = "", url: str = "") -> dict:
    """
    对单条信号做轻量级 AI 分析
    返回: {opportunity, first_step, difficulty, score, verdict}
    """
    text = f"{title}\n{description[:300]}" if description else title

    prompt = f"""你是一个机会分析师。分析以下信息，判断对一个会用AI辅助编程、想做被动收入的大专毕业生有什么机会。

【信号】
标题：{title}
来源：{source}
摘要：{description[:300] if description else "无"}

请用JSON回答，严格按以下格式：
{{
    "opportunity": "一句话说明这里有什么机会（20字以内）",
    "first_step": "第一步具体做什么（30字以内）",
    "difficulty": 1到5的整数（1=复制粘贴就能做，5=需要深入学习）,
    "score": 1到10的整数（综合评分）,
    "verdict": "做"或"看"或"跳"
}}

判断标准：
- "做"：低成本、能快速验证、有明确需求
- "看"：有意思但需要更多信息
- "跳"：离变现太远、不是你的方向

只返回JSON，不要其他内容。"""

    try:
        resp = requests.post(
            DEEPSEEK_API_URL,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + DEEPSEEK_API_KEY
            },
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 300
            },
            timeout=30
        )

        if resp.status_code == 200:
            result = resp.json()
            content_str = result["choices"][0]["message"]["content"].strip()
            # 清理 markdown 代码块
            if content_str.startswith("```"):
                content_str = content_str.split("\n", 1)[1]
                content_str = content_str.rsplit("```", 1)[0].strip()
            return json.loads(content_str)
        else:
            return {"error": f"API返回{resp.status_code}", "verdict": "跳", "score": 0}

    except json.JSONDecodeError:
        return {"error": "JSON解析失败", "verdict": "跳", "score": 0}
    except Exception as e:
        return {"error": str(e), "verdict": "跳", "score": 0}


def batch_analyze_signals(opportunities: list, max_count: int = 15) -> list:
    """
    批量分析信号，最多分析 max_count 条（按分数排序取前N）
    返回: 在原 opportunity 列表上附加 ai_result 字段
    """
    if not DEEPSEEK_API_KEY:
        print("  ⚠️ 未配置 DEEPSEEK_API_KEY，跳过 AI 分析")
        return opportunities

    # 按总分排序，只分析前 max_count 条
    sorted_opps = sorted(opportunities, key=lambda x: x["result"].total_score, reverse=True)
    to_analyze = sorted_opps[:max_count]

    print(f"  AI 分析前 {len(to_analyze)} 条信号...")

    analyzed = []
    for i, opp in enumerate(to_analyze):
        signal = opp["signal"]
        title = signal.title[:80]  # 截断标题省 token
        desc = signal.description[:200] if signal.description else ""

        print(f"    [{i+1}/{len(to_analyze)}] {title[:50]}...")

        ai_result = analyze_signal(
            title=title,
            description=desc,
            source=signal.source,
            url=signal.url
        )

        opp["ai_result"] = ai_result
        analyzed.append(opp)

        # 限速，避免 API 压力
        time.sleep(0.3)

    # 没被分析的也保留，标记为未分析
    for opp in sorted_opps[max_count:]:
        opp["ai_result"] = {"verdict": "未分析", "score": 0}
        analyzed.append(opp)

    return analyzed


def format_signal_ai_markdown(ai_result: dict) -> str:
    """将 AI 分析结果格式化为 Obsidian Markdown"""
    if "error" in ai_result:
        return f"⚠️ AI 分析失败: {ai_result['error']}"

    verdict = ai_result.get("verdict", "跳")
    score = ai_result.get("score", 0)
    emoji = "🔥" if verdict == "做" else "👀" if verdict == "看" else "⏭️"

    lines = [
        f"{emoji} **AI评分: {score}/10** [{verdict}]",
        "",
        f"**机会:** {ai_result.get('opportunity', '无')}",
        f"**第一步:** {ai_result.get('first_step', '无')}",
        f"**难度:** {'⭐' * ai_result.get('difficulty', 0)} ({ai_result.get('difficulty', '?')}/5)",
    ]

    return "\n".join(lines)
