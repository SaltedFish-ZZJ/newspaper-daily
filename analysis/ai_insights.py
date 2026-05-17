"""
AI套利视角分析模块
使用DeepSeek API对高价值文章生成套利视角
"""
import requests
import json
import time
from typing import Dict, Any

DEEPSEEK_API_KEY = "sk-e15a3cc6a32a4ac784e466a0abaf3ffe"
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"

# 套利关键词 - 有商业/技术/机会价值的文章
ARBITRAGE_KEYWORDS = [
    # AI/技术核心
    "AI", "人工智能", "智能体", "agent", "编程", "开发", "开源",
    "发布", "上线", "免费", "工具", "平台", "自动化",
    "模型", "机器人", "大模型", "AIGC", "chatgpt", "claude", "copilot",
    # 商业机会
    "创业", "副业", "兼职", "赚钱", "变现", "盈利", "融资", "投资",
    "商业模式", "SaaS", "API", "SDK", "插件", "框架",
    # 市场变化
    "涨价", "降价", "供需", "需求", "供给", "产能", "转型",
    "新趋势", "风口", "蓝海", "红海", "爆发", "增长",
    # 政策机会
    "政策", "扶持", "补贴", "优惠", "鼓励", "试点", "改革",
    "新规", "条例", "管理办法",
    # 产业趋势
    "产业", "供应链", "产业链", "数字化", "智能化", "新技术",
    "变革", "突破", "创新",
    # 消费/市场
    "消费升级", "新零售", "电商", "出海", "跨境",
    # 就业
    "招聘", "人才", "就业", "职业", "岗位", "裁员", "降薪"
]

# 纯财经负面 - 只过滤纯财报/股价分析类
FINANCIAL_NEGATIVE = [
    "毛利率", "净利润", "财务报表", "股价", "市值",
    "季报", "年报", "封测", "晶圆", "代工"
]


def is_valuable_article(title: str) -> bool:
    """判断文章是否有套利分析价值"""
    title_lower = title.lower()
    for neg in FINANCIAL_NEGATIVE:
        if neg in title:
            return False
    for kw in ARBITRAGE_KEYWORDS:
        if kw.lower() in title_lower:
            return True
    return False


def analyze_arbitrage_perspective(title: str, content: str = "", source: str = "") -> Dict[str, Any]:
    """
    调用DeepSeek API分析文章的套利视角
    5维度评分 + 报纸类型权重
    返回: opportunity_score + 5维度得分 + 行动建议
    """
    content_snippet = content[:500] if content else ""

    # 根据报纸类型调整权重提示
    source_weight = ""
    if source in ("人民日报电子报", "北京日报"):
        source_weight = "这篇来自政策类报纸，提高\"政策可转化性\"权重，降低\"竞争蓝海度\"权重（报道领域通常已有大厂关注）。"
    elif source == "参考消息":
        source_weight = "这篇来自参考消息（国际视野），重点关注跨境套利机会（国外新技术+国内空白）。"
    elif source == "南方周末":
        source_weight = "这篇来自南方周末（深度社会报道），重点关注\"行业痛点可见度\"，往往能挖出真实用户需求。"
    elif source == "中国教育报":
        source_weight = "这篇来自教育类报纸，可从升学规划、教辅资料、留学咨询角度挖掘机会。"
    elif source == "工人日报":
        source_weight = "这篇来自工人日报，关注蓝领技能培训、灵活用工平台等小切口。"
    elif source == "中国青年报":
        source_weight = "这篇来自青年报，关注青年就业、创业案例，可直接参考其商业模式。"

    prompt = (
        "你是一个专门从严肃新闻中挖掘个人商业机会的专家。请按照以下三个核心维度评分。\n\n"
        + "【新闻】\n"
        + "标题：" + title + "\n"
        + "摘要：" + content_snippet + "\n"
        + "来源：" + source + "\n\n"
        + source_weight + "\n\n"
        + "【评分标准 — 三个维度，每个0-3分】\n\n"
        + "A. 商业机会可见度（权重40%）\n"
        + "  0=纯政策口号，无具体场景\n"
        + "  1=提及行业方向，但无个人切入点\n"
        + "  2=点出具体问题/需求，可联想到服务\n"
        + "  3=直接给出案例或明确的小玩家机会\n\n"
        + "B. 个人可执行性（权重35%）\n"
        + "  0=需要资质/资金/团队/政商关系\n"
        + "  1=需要学新技能（1-3个月）或少量资金\n"
        + "  2=现有技能基本够用，只需简单学习\n"
        + "  3=立刻能用现有能力（编程/写作/工具）上手\n\n"
        + "C. 变现距离（权重25%）\n"
        + "  0=纯公益/政策，无付费可能\n"
        + "  1=需长期培育市场，1年内难变现\n"
        + "  2=已有类似付费服务（可模仿）\n"
        + "  3=刚需，用户明确愿意付费\n\n"
        + "【计算公式】\n"
        + "原始分 = (A得分 × 0.4 + B得分 × 0.35 + C得分 × 0.25) × 3.33\n"
        + "（乘以3.33把总分拉到0-10区间）\n\n"
        + "【机会等级】\n"
        + "8-10分：有明确的小玩家切入点，低成本/零成本可启动，短期（3个月内）可变现。\n"
        + "5-7分：有机会，但需要一定资源/人脉/时间积累。\n"
        + "2-4分：趋势性信号，距离个人变现较远。\n"
        + "1分：纯政治新闻/社会新闻，没有可操作的商业机会。\n\n"
        + "【逆向信号分析 — 识别文章的修辞指纹和隐藏意图】\n"
        + "请分析这篇文章使用了哪些修辞手法来引导读者，以及背后隐藏的真实意图。\n"
        + "重点关注：情绪操纵词、逻辑漏洞、时间压力、命令/建议语气、模糊表述等。\n\n"
        + "请用JSON格式回答：\n"
        + "{\n"
        + '    "score_a": 商业机会可见度得分(0-3),\n'
        + '    "score_b": 个人可执行性得分(0-3),\n'
        + '    "score_c": 变现距离得分(0-3),\n'
        + '    "opportunity_score": 计算后的总分(0-10, 保留1位小数),\n'
        + '    "opportunity_level": "立即行动/值得跟踪/宏观信号/忽略",\n'
        + '    "action_suggestion": "一句话，具体可执行的行动建议",\n'
        + '    "scoring_reason": "简要说明三个维度的打分依据",\n'
        + '    "who_complains": "谁在抱怨？哪些群体有未被满足的需求？",\n'
        + '    "hidden_cost": "真实成本被隐藏了什么？",\n'
        + '    "what_can_small_player_do": "小玩家能做什么？",\n'
        + '    "reverse_reading": "反面解读：主流观点忽略了什么？",\n'
        + '    "signal_fingerprint": "文章的修辞指纹标签，用逗号分隔，如：情绪/夸大宣传,逻辑/强行因果,时间/短期压力",\n'
        + '    "hidden_intent": "文章试图引导读者相信什么？谁是这个叙事的受益者？",\n'
        + '    "missing_voice": "谁的声音没有被听到？哪些角度被刻意忽略？"\n'
        + "}\n\n"
        + "只返回JSON，不要其他解释。如果完全没有商业机会，评分全部维度给0，但逆向分析仍需完成。"
    )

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
                "max_tokens": 800
            },
            timeout=30
        )

        if resp.status_code == 200:
            result = resp.json()
            content_str = result["choices"][0]["message"]["content"]
            content_str = content_str.strip()
            if content_str.startswith("```"):
                content_str = content_str.split("\n", 1)[1]
                content_str = content_str.rsplit("```", 1)[0].strip()
            return json.loads(content_str)
        else:
            return {"error": "API返回" + str(resp.status_code)}

    except Exception as e:
        return {"error": str(e)}


def format_insights_markdown(insights: Dict[str, Any]) -> str:
    """将AI分析结果格式化为Markdown - 3维度版本"""
    if "error" in insights:
        return "AI分析失败: " + insights["error"]

    score = insights.get("opportunity_score", 0)
    level = insights.get("opportunity_level", "未知")
    level_emoji = "🔥" if score >= 8 else "💡" if score >= 5 else "📡" if score >= 2 else "⚪"

    sa = insights.get("score_a", "?")
    sb = insights.get("score_b", "?")
    sc = insights.get("score_c", "?")

    lines = [
        level_emoji + " **机会评分: " + str(score) + "/10** [" + level + "]",

        "**维度评分:** 商业可见度(A) " + str(sa) + "/3 | 个人可执行性(B) " + str(sb) + "/3 | 变现距离(C) " + str(sc) + "/3",

        "**行动建议:** " + insights.get("action_suggestion", "未分析"),

        "**谁在抱怨？**",
        insights.get("who_complains", "未分析"),

        "**真实成本被隐藏了什么？**",
        insights.get("hidden_cost", "未分析"),

        "**小玩家能做什么？**",
        insights.get("what_can_small_player_do", "未分析"),

        "**反面解读：**",
        insights.get("reverse_reading", "未分析"),

        "**评分理由:** " + insights.get("scoring_reason", "未分析"),
    ]

    return "\n".join(lines)


def batch_analyze_articles(articles: list, max_per_source: int = 5, source_name: str = ""):
    """
    批量分析文章 - 每个来源最多max_per_source篇
    返回: {文章索引: AI分析结果}
    """
    results = {}
    count = 0

    for i, article in enumerate(articles):
        if count >= max_per_source:
            break

        if not is_valuable_article(article.title):
            continue

        print("    AI分析: " + article.title[:40] + "...")
        insights = analyze_arbitrage_perspective(
            article.title,
            article.content or article.summary or "",
            source_name
        )
        results[i] = insights
        count += 1
        time.sleep(0.5)

    print("    -> AI分析了 " + str(count) + " 篇文章")
    return results
