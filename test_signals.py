#!/usr/bin/env python3
"""
测试信号指纹逆向分析模块
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from analysis.signal_analyzer import analyze_signals, format_signals_markdown, format_reverse_questions_markdown


def test_signal_detection():
    """测试信号检测功能"""
    print("🔍 信号指纹逆向分析测试")
    print("=" * 60)
    
    test_cases = [
        # 标题, 摘要, 预期信号类型
        (
            "教育部要求职业院校加快数字化转型",
            "教育部近日发布通知，要求全国职业院校在年底前完成数字化转型，确保教学质量稳步提升。",
            "命令式+积极但空洞"
        ),
        (
            "经济运行总体平稳，基本实现预期目标",
            "尽管面临外部压力，但我国经济运行总体平稳，主要指标基本符合预期，展现出强大韧性。",
            "逻辑回避+暗示风险"
        ),
        (
            "某科研团队取得历史性突破，成果堪称里程碑",
            "这项成果具有重大意义，将为相关领域发展奠定坚实基础。",
            "夸大宣传"
        ),
        (
            "国务院强调：坚决打赢污染防治攻坚战",
            "会议强调，要大力推动绿色发展，高度重视生态文明建设，确保环境质量持续改善。",
            "命令式+积极空洞"
        ),
        (
            "专家称房地产市场或将迎来新机遇",
            "多位专家表示，房地产市场可能在明年迎来转机，有望实现企稳回升。",
            "模糊词+画饼"
        ),
        (
            "普通本地新闻：某社区举办文艺活动",
            "为丰富居民文化生活，社区组织了文艺演出和手工制作活动。",
            "无信号"
        ),
        (
            "国家统计局澄清：失业率数据真实可靠",
            "针对外界质疑，相关部门驳斥了数据造假说法，否认存在统计口径问题。",
            "防御式"
        ),
    ]
    
    total_signals = 0
    for i, (title, summary, expected) in enumerate(test_cases, 1):
        print(f"\n--- 测试 {i} ---")
        print(f"标题: {title}")
        print(f"摘要: {summary[:50]}...")
        print(f"预期: {expected}")
        
        result = analyze_signals(title, summary)
        signals = result["signals"]
        
        if signals:
            print(f"✓ 检测到 {len(signals)} 个信号:")
            for s in signals:
                print(f"  • {s}")
            total_signals += 1
            
            # 显示反向问题
            if result["questions"]:
                print("反向问题:")
                for q in result["questions"]:
                    print(f"  - {q}")
        else:
            print("  (无信号)")
    
    print("\n" + "=" * 60)
    print(f"测试完成: {total_signals}/{len(test_cases)} 条标题检测到信号")


def test_obsidian_format():
    """测试Obsidian输出格式"""
    print("\n\n📝 Obsidian输出格式测试")
    print("=" * 60)
    
    title = "国务院要求各地加快推进乡村振兴"
    summary = "会议强调，要大力推动农村产业发展，高度重视农民增收问题，确保脱贫攻坚成果持续巩固。"
    
    result = analyze_signals(title, summary)
    
    # 模拟formatter.py中的callout输出
    print("\n--- 模拟Obsidian Callout输出 ---")
    if result["signal_count"] > 0:
        print("> [!warning]- 🧩 逆向信号 #信号分析")
        print(f"> {format_signals_markdown(result['signals'])}")
        print("> ")
        for q in result["questions"]:
            print(f"> - {q}")
    
    print("\n--- 原始JSON格式 ---")
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    test_signal_detection()
    test_obsidian_format()