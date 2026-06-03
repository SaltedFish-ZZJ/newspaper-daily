"""
机会过滤器
根据能力画像和评分规则过滤信息源，识别高价值机会
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class Opportunity:
    """机会数据结构"""
    title: str
    source: str
    url: str
    description: str
    ability_score: float = 0.0      # 能力匹配 (0-3)
    leverage_score: float = 0.0     # 收益杠杆 (0-3)
    timing_score: float = 0.0       # 时效性 (0-3)
    payment_score: float = 0.0      # 付费意愿 (0-3)
    total_score: float = 0.0        # 总分
    action: str = "ignore"          # action: "ignore", "prototype", "immediate"
    notes: str = ""                 # 备注
    discovered_at: str = ""         # 发现时间


class OpportunityFilter:
    """机会过滤器"""
    
    def __init__(self):
        # 用户能力画像
        self.profile = {
            "name": "平躺仙人",
            "role": "即将毕业的大学生",
            "goal": "建立被动收入，不用上班也能养活自己",
            
            # 会什么
            "skills": [
                "AI辅助编程（核心能力，能把想法变成代码）",
                "HTML前端（能用AI写）",
                "持久工作能力（坐得住）"
            ],
            
            # 有什么
            "resources": {
                "time": "相对充裕（还没上班）",
                "server": "无（本地电脑D盘）",
                "budget": "极低（不愿花钱买token/API）",
                "vpn": "有",
                "library": "有接触面"
            },
            
            # 愿意做什么
            "willing_to": [
                "偏技术方向（不是体力活）",
                "被动收入优先（不想每天上班8小时）",
                "现阶段什么都愿意试"
            ],
            
            # 避免什么
            "avoid": [
                "纯体力/时间换钱",
                "低技术含量重复劳动"
            ]
        }
        
        # 评分规则 - 新闻标题版本
        self.scoring_rules = {
            # 能力匹配规则 - 适合新闻标题
            "ability_signals": {
                "positive_keywords": [
                    # 产品/工具类
                    "工具", "平台", "服务", "助手", "神器", "一键", "自动化",
                    # 技术实现类
                    "开源", "免费", "替代", "解决方案", "API", "脚本",
                    # 机会信号
                    "新功能", "新版", "升级", "发布", "上线", "内测",
                    # 市场需求
                    "痛点", "需求", "用户", "市场", "趋势", "机会",
                    # AI/技术方向（你感兴趣）
                    "AI", "人工智能", "智能体", "agent", "大模型", "GPT",
                    "编程", "开发", "代码", "开发者", "程序员",
                    # 英文关键词（Hacker News等英文源）
                    "open source", "open-source", "tool", "api", "automation",
                    "agent", "llm", "gpt", "claude", "gemini", "copilot",
                    "developer", "coding", "programming", "startup", "launch",
                    "release", "show hn", "saas", "indie", "side project",
                    "passive income", "monetize", "freelance", "no-code", "low-code"
                ],
                "negative": [
                    "需要专业资质", "需要大量资金", "需要团队", "算法复杂",
                    "硬件依赖", "芯片", "量子", "航天", "医疗资质",
                    # 纯财经新闻（没有技术机会价值）
                    "营收", "毛利率", "净亏", "净利润", "财务报表",
                    "股价", "市值", "财报", "季报", "年报",
                    # 纯硬件制造（不适合软件方向）
                    "封测", "晶圆", "代工", "制造产能"
                ]
            },
            
            # 收益杠杆规则 - 适合新闻标题
            "leverage_signals": {
                "high_leverage": [  # 1.5分
                    "融资", "投资", "估值", "营收", "收入", "盈利",
                    "付费", "订阅", "商业模式", "变现", "赚钱",
                    "市场规模", "万亿", "千亿", "百亿",
                    "revenue", "funding", "subscription", "monetize", "pricing"
                ],
                "medium_leverage": [  # 1.0分
                    "用户增长", "日活", "月活", "下载量", "注册",
                    "SaaS", "平台", "生态", "流量", "获客",
                    "智能体", "agent", "AI", "编程", "开发工具", "助手",
                    "users", "growth", "platform", "saas", "traffic", "developer"
                ],
                "low_leverage": [  # 0.5分
                    "开源", "社区", "品牌", "影响力", "教程", "培训",
                    "open source", "community", "tutorial", "learning"
                ]
            },
            
            # 时效性规则 - 适合新闻标题
            "timing_signals": {
                "urgent": [  # 3分
                    "刚刚", "今日", "最新", "首发", "首次", "第一批",
                    "刚发布", "刚上线", "刚完成", "刚获得"
                ],
                "fresh": [  # 2分
                    "本周", "近期", "最近", "2025", "2026",
                    "新趋势", "新机会", "新模式", "新技术",
                    # 发布/上线类新闻
                    "发布", "上线", "推出", "开放", "公布", "揭晓"
                ],
                "normal": [  # 1.5分
                    "持续", "增长", "发展", "推进", "升级"
                ]
            },
            
            # 付费意愿规则 - 适合新闻标题
            "payment_signals": {
                "high": [  # 3分
                    "付费用户", "订阅", "年费", "月费", "价格",
                    "收入", "营收", "盈利", "赚钱", "变现"
                ],
                "medium": [  # 2分
                    "商业化", "商业模式", "市场", "需求",
                    "用户付费", "企业付费", "B端", "C端"
                ],
                "low": [  # 1分
                    "免费", "开源", "白嫖", "降低成本"
                ]
            }
        }
    
    def calculate_ability_score(self, opportunity_text: str) -> float:
        """计算能力匹配分数 (0-3) - 适合新闻标题和信号标题"""
        text = opportunity_text.lower()  # 统一小写，支持英文匹配

        # 检查负面信号
        for negative in self.scoring_rules["ability_signals"]["negative"]:
            if negative.lower() in text:
                return 0.0

        # 检查正面关键词（大小写不敏感）
        match_count = 0
        for keyword in self.scoring_rules["ability_signals"]["positive_keywords"]:
            if keyword.lower() in text:
                match_count += 1

        # 根据匹配数量打分（信号标题短，放宽默认分）
        if match_count >= 3:
            return 3.0
        elif match_count >= 2:
            return 2.5
        elif match_count >= 1:
            return 2.0
        else:
            return 1.5  # 信号源默认给1.5（原来是1.0）
    
    def calculate_leverage_score(self, opportunity_text: str) -> float:
        """计算收益杠杆分数 (0-3) - 适合新闻标题和信号标题"""
        text = opportunity_text.lower()
        score = 0.0

        # 高杠杆关键词 (1.5分)
        for keyword in self.scoring_rules["leverage_signals"]["high_leverage"]:
            if keyword.lower() in text:
                score += 1.5
                break

        # 中杠杆关键词 (1.0分)
        for keyword in self.scoring_rules["leverage_signals"]["medium_leverage"]:
            if keyword.lower() in text:
                score += 1.0
                break

        # 低杠杆关键词 (0.5分)
        for keyword in self.scoring_rules["leverage_signals"]["low_leverage"]:
            if keyword.lower() in text:
                score += 0.5
                break

        return max(score, 0.5)
    
    def calculate_timing_score(self, opportunity_text: str) -> float:
        """计算时效性分数 (0-3) - 适合新闻标题和信号标题"""
        text = opportunity_text.lower()

        for keyword in self.scoring_rules["timing_signals"]["urgent"]:
            if keyword.lower() in text:
                return 3.0

        for keyword in self.scoring_rules["timing_signals"]["fresh"]:
            if keyword.lower() in text:
                return 2.0

        for keyword in self.scoring_rules["timing_signals"]["normal"]:
            if keyword.lower() in text:
                return 1.5

        return 1.5  # 信号源默认1.5（原来是1.0）
    
    def calculate_payment_score(self, opportunity_text: str) -> float:
        """计算付费意愿分数 (0-3) - 适合新闻标题和信号标题"""
        text = opportunity_text.lower()

        for keyword in self.scoring_rules["payment_signals"]["high"]:
            if keyword.lower() in text:
                return 3.0

        for keyword in self.scoring_rules["payment_signals"]["medium"]:
            if keyword.lower() in text:
                return 2.0

        for keyword in self.scoring_rules["payment_signals"]["low"]:
            if keyword.lower() in text:
                return 1.0

        return 1.0  # 信号源默认1.0（原来是0.5）
    
    def calculate_total_score(self, opportunity: Opportunity) -> float:
        """计算总分"""
        return (opportunity.ability_score * 
                opportunity.leverage_score * 
                opportunity.timing_score * 
                opportunity.payment_score)
    
    def determine_action(self, total_score: float) -> str:
        """确定行动建议"""
        # 总分范围约 0-81（3×3×3×3）
        # 信号标题短，默认分低，阈值相应下调
        if total_score >= 8:
            return "immediate"  # 立即行动
        elif total_score >= 3:
            return "prototype"  # 先做最小原型验证
        else:
            return "ignore"  # 忽略
    
    def filter_opportunity(self, title: str, description: str, source: str = "", url: str = "") -> Opportunity:
        """过滤单个机会"""
        # 合并文本用于分析
        analysis_text = f"{title} {description}"
        
        # 创建机会对象
        opportunity = Opportunity(
            title=title,
            source=source,
            url=url,
            description=description,
            discovered_at=datetime.now().isoformat()
        )
        
        # 计算各维度分数
        opportunity.ability_score = self.calculate_ability_score(analysis_text)
        opportunity.leverage_score = self.calculate_leverage_score(analysis_text)
        opportunity.timing_score = self.calculate_timing_score(analysis_text)
        opportunity.payment_score = self.calculate_payment_score(analysis_text)
        
        # 计算总分
        opportunity.total_score = self.calculate_total_score(opportunity)
        
        # 确定行动建议
        opportunity.action = self.determine_action(opportunity.total_score)
        
        return opportunity
    
    def filter_batch(self, opportunities: List[Dict]) -> List[Opportunity]:
        """批量过滤机会"""
        results = []
        
        for opp_data in opportunities:
            title = opp_data.get("title", "")
            description = opp_data.get("description", "")
            source = opp_data.get("source", "")
            url = opp_data.get("url", "")
            
            filtered_opp = self.filter_opportunity(title, description, source, url)
            results.append(filtered_opp)
        
        # 按分数排序
        results.sort(key=lambda x: x.total_score, reverse=True)
        
        return results


# 示例用法
if __name__ == "__main__":
    # 创建过滤器实例
    filter = OpportunityFilter()
    
    # 示例机会数据
    sample_opportunities = [
        {
            "title": "有没有批量把Markdown转PDF的工具",
            "description": "Notion导出的太丑了，有没有好用的转换工具？",
            "source": "V2EX",
            "url": "https://v2ex.com/t/123456"
        },
        {
            "title": "求一个简单的自动化脚本",
            "description": "每天需要处理Excel文件，手动太麻烦了",
            "source": "知乎",
            "url": "https://zhihu.com/question/123456"
        }
    ]
    
    # 过滤机会
    filtered = filter.filter_batch(sample_opportunities)
    
    # 输出结果
    for opp in filtered:
        print(f"\n标题: {opp.title}")
        print(f"来源: {opp.source}")
        print(f"分数: {opp.total_score:.1f}")
        print(f"行动: {opp.action}")
        print(f"详情: 能力{opp.ability_score:.1f} × 杠杆{opp.leverage_score:.1f} × 时效{opp.timing_score:.1f} × 付费{opp.payment_score:.1f}")