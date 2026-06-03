"""信号源模块 - 精简版，只保留有信息差的源"""

from .github_trending import GithubTrendingScraper
from .sspai import SSPAIScraper
from .tmtpost import TMTPostScraper
from .openai_blog import OpenAIBlogScraper
from .hackernews import HackerNewsScraper

# 精简后的信号源（砍掉大众源，只留有信息差的）
ALL_SIGNAL_SCRAPERS = [
    GithubTrendingScraper,   # GitHub Trending - 直接看什么项目火，能包装
    HackerNewsScraper,       # Hacker News - 英文开发者圈，信息差最大
    OpenAIBlogScraper,       # OpenAI Blog - 官方动态，第一时间知道能抢先
    SSPAIScraper,            # 少数派 - 效率工具，偶尔有可用的
    TMTPostScraper,          # 钛媒体 - 科技商业深度，量少但有料
]

# 砍掉的源及原因：
# - 36氪 / 36氪热榜：太大众，所有人都能看到，没有信息差
# - IT之家：资讯搬运站，没有深度
# - arXiv AI论文：学术论文离变现太远
# - DeepMind Blog：跟OpenAI重叠，偏学术
# - NVIDIA Blog：偏硬件/算力，不适合个人切入
