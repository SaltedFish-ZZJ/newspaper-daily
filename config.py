import os

# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 输出目录 - 统一到 Dashboard
DASHBOARD_DIR = r"D:\Obsidian_Work\Vault\Dashboard"
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
NEWS_OUTPUT_DIR = r"D:\Obsidian_Work\Vault\news"
OPPORTUNITIES_OUTPUT_DIR = r"D:\Obsidian_Work\Vault\opportunities"
AI_NEWS_OUTPUT_DIR = r"D:\Obsidian_Work\Vault\ai_news"

# Obsidian输出目录（保留兼容性）
OBSIDIAN_OUTPUT_DIR = r"D:\Obsidian_Work\Vault\news"

# 抓取设置
REQUEST_TIMEOUT = 30  # 请求超时秒数
REQUEST_DELAY = 0.5   # 请求间隔秒数（避免被限制）
MAX_ARTICLES = 15     # 每家报纸最多抓取文章数
MAX_CONTENT_ARTICLES = 10  # 每家报纸最多抓取内容的文章数（控制速度）
RSS_MAX_AGE_DAYS = 7       # RSS文章最大保留天数，超过此天数的文章会被过滤

# 北京日报（新京报）配置
BEIJING_URL = "https://www.bjnews.com.cn"
BEIJING_SECTIONS = {
    "时事": "/news",
    "北京": "/beijing",
    "国际": "/guoji",
    "深读": "/depth",
}

# 中国教育报配置
JIAOYU_URL = "http://www.jyb.cn"

# 人民日报RSS频道
PEOPLE_CHANNELS = {
    "要闻": "http://www.people.com.cn/rss/yaowen.xml",
    "国际": "http://www.people.com.cn/rss/guoji.xml",
    "财经": "http://www.people.com.cn/rss/caijing.xml",
    "科技": "http://www.people.com.cn/rss/keji.xml",
}
