#!/usr/bin/env python3
"""
主题分类器 - 基于关键词规则的主题分类
"""

import re
from collections import defaultdict


# 主题关键词库
TOPIC_KEYWORDS = {
    "政治": [
        "习近平", "党中央", "国务院", "人大", "政协", "政府", "政策", "法规",
        "改革", "治理", "决策", "部署", "党", "中央", "国家主席", "总理",
        "十五五", "规划", "战略", "方针", "体制", "机制", "立法", "监督",
        "反腐", "廉政", "党建", "组织", "干部", "公务员", "选举", "民主"
    ],
    "外交": [
        "外交", "会晤", "会谈", "访问", "出访", "国事访问", "建交", "双边",
        "多边", "合作", "伙伴", "命运共同体", "一带一路", "峰会", "对话",
        "条约", "协定", "联合声明", "外交部", "大使", "领事", "签证",
        "联合国", "安理会", "世卫组织", "世贸组织", "国际组织",
        "美国", "俄罗斯", "日本", "韩国", "英国", "法国", "德国", "东盟",
        "欧盟", "非盟", "阿拉伯", "中东", "亚太", "欧洲", "非洲", "拉美"
    ],
    "经济": [
        "经济", "GDP", "增长", "投资", "贸易", "出口", "进口", "消费",
        "市场", "企业", "公司", "产业", "工业", "制造业", "服务业",
        "金融", "银行", "股市", "证券", "基金", "保险", "货币", "汇率",
        "财政", "税收", "预算", "债务", "融资", "贷款", "利率",
        "国企", "民企", "外企", "创业", "就业", "失业", "工资", "收入",
        "物价", "通胀", "CPI", "PPI", "采购", "供应链", "产业链",
        "新能源", "碳中和", "碳达峰", "绿色发展", "循环经济"
    ],
    "科技": [
        "科技", "技术", "创新", "研发", "专利", "知识产权",
        "人工智能", "AI", "机器学习", "深度学习", "大模型", "ChatGPT",
        "芯片", "半导体", "集成电路", "处理器", "GPU", "CPU",
        "5G", "6G", "通信", "物联网", "智能家居",
        "量子", "量子计算", "量子通信", "超导",
        "航天", "卫星", "火箭", "飞船", "空间站", "探月", "火星",
        "机器人", "无人机", "自动驾驶", "智能驾驶",
        "生物技术", "基因", "疫苗", "医药", "新药", "临床",
        "新材料", "纳米", "石墨烯", "碳纤维",
        "区块链", "元宇宙", "虚拟现实", "AR", "VR", "Web3",
        "云计算", "大数据", "数据中心", "算力",
        "操作系统", "软件", "芯片", "半导体", "光刻机"
    ],
    "社会": [
        "社会", "民生", "社区", "基层", "群众", "人民", "公民",
        "教育", "学校", "大学", "高校", "中小学", "幼儿园", "教师",
        "医疗", "医院", "医生", "护士", "医保", "养老", "社保",
        "住房", "房地产", "楼市", "租房", "保障房", "公积金",
        "交通", "铁路", "高铁", "地铁", "公交", "机场", "港口",
        "环保", "环境", "污染", "空气", "水", "土壤", "垃圾", "回收",
        "食品", "安全", "质量", "监管", "检查", "标准",
        "就业", "招聘", "求职", "创业", "培训", "技能",
        "扶贫", "乡村振兴", "城乡", "农村", "农业", "农民",
        "人口", "生育", "结婚", "离婚", "老龄化", "养老"
    ],
    "文化": [
        "文化", "文明", "传统", "非遗", "遗产", "博物馆", "图书馆",
        "文学", "小说", "诗歌", "散文", "作家", "诗人",
        "艺术", "美术", "书法", "绘画", "雕塑", "展览",
        "音乐", "歌曲", "演唱会", "音乐会", "乐器",
        "电影", "电视", "综艺", "节目", "演员", "导演",
        "体育", "奥运", "亚运", "世界杯", "比赛", "冠军", "运动员",
        "旅游", "景区", "景点", "游客", "酒店", "民宿",
        "宗教", "佛教", "道教", "伊斯兰", "基督教", "教堂", "寺庙"
    ],
    "法治": [
        "法律", "法规", "司法", "法院", "检察院", "公安", "警察",
        "案件", "审判", "判决", "诉讼", "起诉", "辩护", "律师",
        "犯罪", "刑事", "民事", "行政", "违法", "违规",
        "知识产权", "专利", "商标", "版权", "著作权",
        "宪法", "民法", "刑法", "行政法", "劳动法",
        "仲裁", "调解", "公证", "执行", "拘留", "逮捕"
    ],
    "军事": [
        "军事", "军队", "解放军", "武警", "国防", "武器", "装备",
        "演习", "训练", "战备", "边防", "海防", "空防",
        "航母", "战斗机", "导弹", "坦克", "舰艇", "潜艇",
        "核武器", "战略", "战术", "情报", "侦察", "电子战",
        "军工", "兵工", "航天", "卫星", "北斗"
    ],
    "灾害": [
        "地震", "洪水", "台风", "暴雨", "干旱", "火灾", "事故",
        "救援", "救灾", "应急", "预警", "防灾", "减灾",
        "安全生产", "事故", "爆炸", "坍塌", "交通事故",
        "疫情", "传染病", "防控", "疫苗", "检测", "隔离"
    ],
    "港澳台": [
        "香港", "澳门", "台湾", "两岸", "港澳", "台胞", "台商",
        "一国两制", "基本法", "统一", "台独", "九二共识",
        "粤港澳", "大湾区", "海峡"
    ],
    "国际": [
        "美国", "俄罗斯", "日本", "韩国", "英国", "法国", "德国", "印度",
        "中东", "乌克兰", "加沙", "巴以", "冲突", "战争", "和平",
        "联合国", "欧盟", "非盟", "北约", "制裁", "援助", "难民"
    ],
    "农业": [
        "农业", "农村", "农民", "粮食", "水稻", "小麦", "玉米", "大豆",
        "蔬菜", "水果", "畜牧", "养殖", "渔业", "农机", "种子", "化肥",
        "农村振兴", "脱贫攻坚", "耕地", "农田", "水利", "灌溉"
    ],
    "能源": [
        "能源", "石油", "天然气", "煤炭", "电力", "核电", "水电",
        "风电", "光伏", "新能源", "清洁能源", "储能", "电池", "氢能",
        "电网", "输电", "配电", "碳排放", "减排", "绿色能源"
    ],
}


def classify_article(title: str, content: str) -> list:
    """文章主题分类，返回匹配的主题列表"""
    text = title + " " + (content or "")
    
    matched_topics = []
    topic_scores = {}
    
    for topic, keywords in TOPIC_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            # 标题中出现权重更高
            title_count = title.count(keyword)
            content_count = text.count(keyword)
            score += title_count * 3 + content_count
        
        if score > 0:
            topic_scores[topic] = score
    
    # 按得分排序，返回得分最高的主题
    if topic_scores:
        sorted_topics = sorted(topic_scores.items(), key=lambda x: x[1], reverse=True)
        # 返回得分前3的主题
        matched_topics = [t[0] for t in sorted_topics[:3]]
    
    return matched_topics


def format_topics_markdown(topics: list) -> str:
    """格式化主题为Markdown"""
    if not topics:
        return ""
    
    tags = " ".join([f"#{t}" for t in topics])
    return f"🏷️ **主题**: {tags}"


# 主题索引类
class TopicIndex:
    """主题索引管理器"""
    
    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.topic_articles = defaultdict(list)
    
    def add_article(self, article_info: dict, topics: list):
        """添加文章到主题索引"""
        for topic in topics:
            self.topic_articles[topic].append(article_info)
    
    def save_topic_pages(self) -> list:
        """保存所有主题页面"""
        import os
        
        topic_dir = os.path.join(self.output_dir, "topics")
        os.makedirs(topic_dir, exist_ok=True)
        
        saved_files = []
        
        for topic, articles in self.topic_articles.items():
            filepath = os.path.join(topic_dir, f"{topic}.md")
            content = self._generate_topic_page(topic, articles)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            
            saved_files.append(filepath)
        
        return saved_files
    
    def _generate_topic_page(self, topic: str, articles: list) -> str:
        """生成主题页面内容"""
        from datetime import datetime
        
        lines = []
        lines.append(f"# {topic}")
        lines.append("")
        lines.append(f"**类型**: 🏷️ 主题")
        lines.append(f"**相关文章数**: {len(articles)}")
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("## 📰 相关报道")
        lines.append("")
        
        # 按日期分组
        by_date = defaultdict(list)
        for article in articles:
            date = article.get("date", "未知")
            by_date[date].append(article)
        
        for date in sorted(by_date.keys(), reverse=True):
            lines.append(f"### {date}")
            lines.append("")
            for article in by_date[date]:
                source = article.get("source", "")
                title = article.get("title", "")
                url = article.get("url", "#")
                lines.append(f"- [{title}]({url}) - {source}")
            lines.append("")
        
        return "\n".join(lines)
    
    def save_topic_index(self) -> str:
        """保存主题索引页"""
        import os
        from datetime import datetime
        
        filepath = os.path.join(self.output_dir, "topics", "_index.md")
        
        lines = []
        lines.append("# 🏷️ 主题索引")
        lines.append("")
        lines.append(f"**更新时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        # 按文章数量排序
        sorted_topics = sorted(self.topic_articles.items(), key=lambda x: len(x[1]), reverse=True)
        
        for topic, articles in sorted_topics:
            lines.append(f"- [[{topic}]] ({len(articles)}篇)")
        
        lines.append("")
        
        content = "\n".join(lines)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        return filepath
