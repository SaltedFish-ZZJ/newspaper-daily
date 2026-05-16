"""
纯规则实体提取器（不用AI）
从新闻文章中提取人名、地名、机构、关键词
"""

import re
from typing import List, Set


# ==================== 实体库 ====================

# 常见中国人名（姓氏 + 名字模式）
# 注意：只匹配明确的人名，避免误匹配
PERSON_NAMES = [
    # 领导人
    "习近平", "李强", "赵乐际", "王沪宁", "蔡奇", "丁薛祥", "李希",
    "王毅", "王小洪", "何立峰", "张国清", "刘国中",
    # 外国领导人（常见）
    "特朗普", "拜登", "普京", "马克龙", "朔尔茨", "苏纳克",
    "拉赫蒙", "比拉", "哈桑纳尔", "安倍", "岸田", "尹锡悦",
    "莫迪", "李显龙", "安华", "马科斯",
    # 企业家
    "任正非", "马云", "马化腾", "雷军", "李彦宏", "张一鸣",
    "黄峥", "刘强东", "王兴", "丁磊", "曹德旺", "董明珠",
    "宗庆后", "钟睒睒", "曾毓群", "王传福", "李书福", "魏建军",
    # 科学家
    "钟南山", "施一公", "颜宁", "潘建伟", "薛其坤", "张伯礼",
    "屠呦呦",
    # 文体名人
    "成龙", "刘德华", "周杰伦", "郎平", "姚明", "刘翔", "苏炳添",
]

# 中国地名
CHINA_LOCATIONS = [
    # 直辖市
    "北京", "上海", "天津", "重庆",
    # 省份
    "广东", "江苏", "浙江", "山东", "河南", "四川", "湖北", "湖南",
    "福建", "安徽", "河北", "陕西", "辽宁", "江西", "广西", "云南",
    "山西", "贵州", "吉林", "黑龙江", "甘肃", "海南", "宁夏", "青海",
    "西藏", "新疆", "内蒙古",
    # 主要城市
    "广州", "深圳", "杭州", "南京", "武汉", "成都", "重庆", "西安",
    "苏州", "天津", "郑州", "长沙", "青岛", "大连", "宁波", "厦门",
    # 地标
    "人民大会堂", "天安门", "中南海", "钓鱼台",
]

# 外国地名
FOREIGN_LOCATIONS = [
    # 国家
    "美国", "日本", "韩国", "俄罗斯", "英国", "法国", "德国", "印度",
    "澳大利亚", "加拿大", "巴西", "塔吉克斯坦", "文莱", "东盟",
    "意大利", "西班牙", "荷兰", "瑞典", "瑞士", "新加坡", "马来西亚",
    "印度尼西亚", "泰国", "越南", "菲律宾", "巴基斯坦", "沙特",
    "伊朗", "土耳其", "埃及", "南非", "尼日利亚", "墨西哥", "阿根廷",
    # 城市
    "华盛顿", "纽约", "伦敦", "巴黎", "柏林", "东京", "首尔", "新加坡",
    "悉尼", "多伦多", "日内瓦", "维也纳", "布鲁塞尔", "莫斯科",
    # 地区
    "中东", "欧洲", "亚洲", "非洲", "拉美", "东南亚", "南亚", "中亚",
    "东欧", "西欧", "北欧", "南欧", "北美", "南美", "大洋洲",
]

# 机构名称
ORGANIZATIONS = [
    # 国内机构
    "新华社", "人民日报", "央视", "中央电视台", "光明日报", "经济日报",
    "外交部", "商务部", "教育部", "科技部", "工信部", "发改委",
    "全国人大", "全国政协", "国务院", "中央军委",
    "公安部", "财政部", "人社部", "自然资源部", "生态环境部",
    "住建部", "交通运输部", "农业农村部", "文旅部", "卫健委",
    # 国际组织
    "联合国", "世界银行", "国际货币基金组织", "世界贸易组织",
    "上海合作组织", "金砖国家", "欧盟", "北约",
    "亚太经合组织", "东盟",
    # 企业
    "华为", "阿里巴巴", "腾讯", "百度", "京东", "字节跳动", "小米",
    "比亚迪", "宁德时代", "中芯国际",
    "网易", "美团", "拼多多", "滴滴", "快手", "B站", "知乎",
    "中国移动", "中国联通", "中国电信", "国家电网", "中石油", "中石化",
    "招商银行", "工商银行", "建设银行", "农业银行", "中国银行",
    # 高校
    "清华大学", "北京大学", "复旦大学", "浙江大学", "上海交通大学",
    "南京大学", "中国科学技术大学", "武汉大学", "中山大学", "华中科技大学",
    "中国人民大学", "北京师范大学", "同济大学", "南开大学", "西安交通大学",
    # 科研机构
    "中科院", "社科院", "工程院", "航天科技集团", "航天科工集团",
]

# 关键词库（按主题分类）
KEYWORDS = {
    "科技": [
        "人工智能", "AI", "量子计算", "芯片", "半导体", "5G", "6G",
        "区块链", "元宇宙", "机器人", "自动驾驶", "新能源", "光伏",
        "电池", "储能", "新材料", "生物医药", "基因", "航天", "卫星",
        "云计算", "大数据", "物联网", "工业互联网", "VR", "AR",
        "大模型", "ChatGPT", "深度学习", "机器学习",
    ],
    "经济": [
        "GDP", "通胀", "通缩", "货币政策", "财政政策", "降息", "加息",
        "股市", "楼市", "房地产", "消费", "投资", "出口", "进口",
        "一带一路", "自贸区", "数字经济", "绿色经济", "碳中和",
        "供应链", "产业链", "就业", "创业", "融资", "上市", "IPO",
    ],
    "政治": [
        "外交", "国事访问", "会晤", "峰会", "谈判", "协议", "条约",
        "命运共同体", "全球治理", "多边主义", "单边主义",
        "法治", "改革", "开放", "高质量发展", "现代化",
    ],
    "社会": [
        "教育", "医疗", "就业", "养老", "扶贫", "乡村振兴", "城市化",
        "环保", "生态", "气候", "防灾", "减灾", "安全",
        "人口", "生育", "社保", "医保", "住房", "交通",
    ],
    "文化": [
        "文化", "艺术", "体育", "奥运", "世界杯", "电影", "音乐",
        "旅游", "遗产", "非遗", "阅读", "出版", "博物馆", "图书馆",
    ],
    "军事": [
        "军队", "国防", "军事", "演习", "导弹", "航母", "战斗机",
        "海军", "陆军", "空军", "火箭军", "武警", "维和",
    ],
    "港澳台": [
        "香港", "澳门", "台湾", "两岸", "一国两制", "统一", "台海",
    ],
    "国际": [
        "联合国", "欧盟", "美国", "俄罗斯", "日本", "韩国", "印度",
        "中东", "乌克兰", "加沙", "巴以", "朝鲜",
    ],
    "健康": [
        "疫情", "疫苗", "病毒", "健康", "医院", "医生", "药品",
        "中医", "西医", "慢性病", "传染病", "公共卫生",
    ],
}


# ==================== 提取函数 ====================

def extract_persons(text: str) -> List[str]:
    """提取人名"""
    found = set()
    for name in PERSON_NAMES:
        if name in text:
            found.add(name)
    return sorted(found)


def extract_locations(text: str) -> List[str]:
    """提取地名"""
    found = set()
    for loc in CHINA_LOCATIONS + FOREIGN_LOCATIONS:
        if loc in text:
            found.add(loc)
    return sorted(found)


def extract_organizations(text: str) -> List[str]:
    """提取机构"""
    found = set()
    for org in ORGANIZATIONS:
        if org in text:
            found.add(org)
    return sorted(found)


def extract_keywords(text: str) -> dict:
    """提取关键词（按主题分类）"""
    found = {}
    for topic, words in KEYWORDS.items():
        topic_words = []
        for word in words:
            if word in text:
                topic_words.append(word)
        if topic_words:
            found[topic] = topic_words
    return found


def extract_all_entities(title: str, content: str) -> dict:
    """提取所有实体"""
    full_text = title + " " + content
    
    return {
        "persons": extract_persons(full_text),
        "locations": extract_locations(full_text),
        "organizations": extract_organizations(full_text),
        "keywords": extract_keywords(full_text),
    }


# ==================== 格式化输出 ====================

def format_entities_markdown(entities: dict) -> str:
    """将实体格式化为Markdown"""
    lines = []
    
    # 人物
    if entities["persons"]:
        person_links = [f"[[{p}]]" for p in entities["persons"]]
        lines.append(f"👤 **人物**: {' | '.join(person_links)}")
    
    # 地点
    if entities["locations"]:
        loc_links = [f"[[{l}]]" for l in entities["locations"]]
        lines.append(f"📍 **地点**: {' | '.join(loc_links)}")
    
    # 机构
    if entities["organizations"]:
        org_links = [f"[[{o}]]" for o in entities["organizations"]]
        lines.append(f"🏢 **机构**: {' | '.join(org_links)}")
    
    # 关键词
    if entities["keywords"]:
        tags = []
        for topic, words in entities["keywords"].items():
            tags.append(f"#{topic}")
            for w in words[:3]:  # 每个主题最多3个词
                tags.append(f"#{w}")
        lines.append(f"🏷️ **标签**: {' '.join(tags)}")
    
    if lines:
        return "\n".join(lines)
    return ""


def create_entity_index_page(entity_name: str, entity_type: str, 
                             articles: List[dict], date: str) -> str:
    """创建实体索引页面"""
    lines = []
    lines.append(f"# {entity_name}")
    lines.append("")
    lines.append(f"**类型**: {entity_type}")
    lines.append(f"**最后更新**: {date}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 📰 相关报道")
    lines.append("")
    
    for article in articles:
        source = article.get("source", "")
        title = article.get("title", "")
        url = article.get("url", "")
        date_str = article.get("date", "")
        
        lines.append(f"- [{title}]({url}) - {source} ({date_str})")
    
    lines.append("")
    return "\n".join(lines)


# ==================== 测试 ====================

if __name__ == "__main__":
    # 测试文本
    test_text = """
    新华社北京5月12日电 国家主席习近平在北京人民大会堂同塔吉克斯坦总统拉赫蒙举行会谈。
    双方签署《中塔永久睦邻友好合作条约》，推动人工智能、数字经济等合作。
    王毅参加会见。
    """
    
    entities = extract_all_entities("习近平同塔吉克斯坦总统拉赫蒙会谈", test_text)
    
    print("=== 提取结果 ===")
    print(format_entities_markdown(entities))
