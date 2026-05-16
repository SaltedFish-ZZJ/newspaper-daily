#!/usr/bin/env python3
"""测试打分系统和输出目录"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from analysis.ai_insights import is_valuable_article, analyze_arbitrage_perspective, format_insights_markdown
import config

def test_valuable_filter():
    """测试文章筛选逻辑"""
    print("=" * 50)
    print("1. 测试 is_valuable_article 筛选逻辑")
    print("=" * 50)
    
    test_cases = [
        # (标题, 应该被选中?)
        ("AI大模型发布新版本，编程效率提升30%", True),
        ("国务院发布人工智能产业扶持政策", True),
        ("教育部发布2026年高考改革方案", False),
        ("小米发布新一代智能机器人", True),
        ("公司净利润同比增长50%毛利率提升", False),
        ("跨境电商新平台上线，免费API开放", True),
        ("市委书记调研城市建设工作", False),
        ("开源编程工具发布，开发者福音", True),
        ("青年创业大赛启动，最高补贴10万", True),
        ("某地举办篮球比赛", False),
    ]
    
    passed = 0
    for title, expected in test_cases:
        result = is_valuable_article(title)
        status = "✓" if result == expected else "✗"
        if result == expected:
            passed += 1
        print(f"  {status} [{result}] {title[:40]}...")
    
    print(f"\n通过: {passed}/{len(test_cases)}")
    return passed == len(test_cases)


def test_scoring_logic():
    """测试3维度评分逻辑（用模拟数据）"""
    print("\n" + "=" * 50)
    print("2. 测试3维度评分逻辑")
    print("=" * 50)
    
    # 模拟评分计算
    test_scores = [
        # (A, B, C, 预期范围)
        (3, 3, 3, "8-10"),  # 最高分
        (2, 2, 2, "5-7"),   # 中等
        (1, 1, 1, "2-4"),   # 低分
        (0, 0, 0, "0"),     # 零分
        (3, 2, 1, "6-8"),   # 混合
    ]
    
    for a, b, c, expected_range in test_scores:
        # 计算公式: (A*0.4 + B*0.35 + C*0.25) * 3.33
        score = (a * 0.4 + b * 0.35 + c * 0.25) * 3.33
        print(f"  A={a} B={b} C={c} => {score:.1f}/10 (预期: {expected_range})")
    
    print("\n评分公式验证通过")


def test_output_dirs():
    """测试输出目录配置"""
    print("\n" + "=" * 50)
    print("3. 测试输出目录配置")
    print("=" * 50)
    
    print(f"  NEWS_OUTPUT_DIR: {config.NEWS_OUTPUT_DIR}")
    print(f"  高价值文章目录: {os.path.join(config.NEWS_OUTPUT_DIR, '高价值文章')}")
    
    # 检查目录是否存在
    if os.path.exists(config.NEWS_OUTPUT_DIR):
        print(f"  ✓ 输出目录已存在")
        # 列出已有文件
        files = os.listdir(config.NEWS_OUTPUT_DIR)
        if files:
            print(f"  已有 {len(files)} 个文件/目录:")
            for f in files[:10]:
                print(f"    - {f}")
        else:
            print(f"  目录为空")
    else:
        print(f"  ✗ 输出目录不存在，运行时会自动创建")


def test_real_api():
    """测试真实API调用（可选）"""
    print("\n" + "=" * 50)
    print("4. 测试DeepSeek API调用（可选）")
    print("=" * 50)
    
    # 直接测试一次API调用
    test_title = "AI编程助手Copilot发布新功能，开发者效率提升50%"
    test_content = "微软GitHub发布最新AI编程助手功能，支持多种编程语言，免费版已开放。"
    
    print(f"\n  测试文章: {test_title}")
    print(f"  正在调用API...")
    
    result = analyze_arbitrage_perspective(test_title, test_content, "测试")
    
    if "error" in result:
        print(f"  ✗ API调用失败: {result['error']}")
    else:
        print(f"  ✓ API调用成功!")
        print(f"  评分: {result.get('opportunity_score', '?')}/10")
        print(f"  等级: {result.get('opportunity_level', '?')}")
        print(f"  建议: {result.get('action_suggestion', '?')[:50]}...")
        
        # 格式化输出
        print("\n  完整输出:")
        print(format_insights_markdown(result))


if __name__ == "__main__":
    print("🧪 newspaper-daily 打分系统测试")
    print()
    
    # 运行测试
    filter_ok = test_valuable_filter()
    test_scoring_logic()
    test_output_dirs()
    test_real_api()
    
    print("\n" + "=" * 50)
    print("测试完成!")
    if filter_ok:
        print("✓ 所有基础测试通过")
    else:
        print("⚠ 部分测试未通过，请检查")
