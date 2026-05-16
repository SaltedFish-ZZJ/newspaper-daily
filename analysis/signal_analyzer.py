"""
逆向信号分析模块
从标题/摘要中提取"修辞指纹"，识别文章试图引导的方向
规则层：零成本，快速匹配
"""

# ===== 信号词典 =====
SIGNALS = {
    # 1. 情绪信号（暴露态度）
    "情绪/积极但空洞": ["大力", "坚决", "高度重视", "毋庸置疑", "坚定不移", "全力以赴", "不遗余力"],
    "情绪/消极但克制": ["遗憾", "痛心", "不满", "担忧", "忧虑", "关切", "令人不安"],
    "情绪/暗示风险": ["挑战", "压力", "不确定性", "复杂严峻", "不容乐观", "严峻考验", "暗流涌动"],
    "情绪/夸大宣传": ["前所未有", "历史性", "里程碑", "奇迹", "重大突破", "颠覆性", "划时代"],

    # 2. 逻辑信号（暴露论证漏洞）
    "逻辑/强行因果": ["因此", "必然导致", "由此可见", "充分证明", "显然", "毫无疑问", "毋庸讳言"],
    "逻辑/回避问题": ["总体可控", "基本平稳", "无重大影响", "个别现象", "有待观察", "暂无定论", "基本实现", "总体平稳"],
    "逻辑/转移焦点": ["同时", "另一方面", "不应忽视", "与此同时", "值得注意的是", "但也要看到"],

    # 3. 时间信号（暴露急迫性）
    "时间/长期画饼": ["中长期", "远景", "2035年", "远景目标", "长远来看", "最终目标", "百年"],
    "时间/短期压力": ["立即", "尽快", "限期", "倒计时", "刻不容缓", "当务之急", "势在必行"],

    # 4. 行动信号（暴露真实意图）
    "行动/命令式": ["要求", "必须", "责令", "确保", "坚决执行", "不得", "严禁"],
    "行动/建议式": ["鼓励", "支持", "引导", "推动", "倡导", "积极引导", "有序推进"],
    "行动/防御式": ["澄清", "否认", "驳斥", "辟谣", "正名", "回击", "不实"],

    # 5. 模糊信号（暴露不确定性）
    "模糊/不确定": ["或将", "可能", "有望", "预计", "拟", "探索", "试点"],
}


def detect_signals(title: str, summary: str = "") -> list[str]:
    """
    规则层：从标题+摘要中匹配信号词
    返回匹配到的标签列表，如 ["行动/命令式", "情绪/积极但空洞"]
    """
    text = (title + " " + summary).strip()
    matched = []

    for signal_type, keywords in SIGNALS.items():
        for kw in keywords:
            if kw in text:
                matched.append(signal_type)
                break  # 同一类型只记一次

    return matched


def format_signals_markdown(signals: list[str]) -> str:
    """将信号标签格式化为Markdown"""
    if not signals:
        return ""

    tags = " ".join(f"`#{s}`" for s in signals)
    return f"**信号指纹：** {tags}"


def generate_reverse_questions(signals: list[str]) -> list[str]:
    """根据信号类型生成反向问题"""
    questions = []

    signal_to_question = {
        "情绪/积极但空洞": "这篇文章用了哪些积极但无具体数据的词汇？它试图让我产生什么感受？",
        "情绪/消极但克制": "文章表达不满但又克制，是怕说太多？还是在试探反应？",
        "情绪/暗示风险": "风险描述背后，是谁在承担代价？谁在规避？",
        "情绪/夸大宣传": "用了'历史性''里程碑'这类词，实际成果是什么？数据呢？",
        "逻辑/强行因果": "因果关系是否有充分证据？还是把相关性当因果？",
        "逻辑/回避问题": "文章用'总体可控'回避了什么具体问题？",
        "逻辑/转移焦点": "文章在转移谁的注意力？真正的问题是什么？",
        "时间/长期画饼": "远景目标谁来执行？短期有没有可量化的第一步？",
        "时间/短期压力": "为什么要这么急？压力来自哪里？谁在推？",
        "行动/命令式": "谁在发号施令？被要求的一方有没有发言的机会？",
        "行动/建议式": "这是建议还是变相要求？不执行会怎样？",
        "行动/防御式": "有人在攻击/质疑什么？防御方的回应是否有说服力？",
        "模糊/不确定": "为什么用'可能''有望'这类模糊词？是消息不确切还是刻意留余地？",
    }

    for s in signals:
        if s in signal_to_question:
            questions.append(signal_to_question[s])

    # 始终追加两个通用问题
    questions.append("谁的声音没有被听到？")
    questions.append("如果反过来理解，可能得出什么结论？")

    return questions


def format_reverse_questions_markdown(questions: list[str]) -> str:
    """格式化反向问题为Markdown"""
    if not questions:
        return ""

    lines = ["**🔍 反向问题：**"]
    for q in questions:
        lines.append(f"- {q}")
    return "\n".join(lines)


def analyze_signals(title: str, summary: str = "") -> dict:
    """
    完整信号分析入口
    返回: {"signals": [...], "questions": [...], "signal_count": N}
    """
    signals = detect_signals(title, summary)
    questions = generate_reverse_questions(signals) if signals else []

    return {
        "signals": signals,
        "questions": questions,
        "signal_count": len(signals),
    }
