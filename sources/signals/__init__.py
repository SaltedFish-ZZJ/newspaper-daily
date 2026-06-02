"""信号源模块 - 全部无需VPN"""

from .github_trending import GithubTrendingScraper
from .sspai import SSPAIScraper
from .thirtysixkr import ThirtySixKrScraper
from .ithome import ITHomeScraper
from .tmtpost import TMTPostScraper
from .thirtysixkr_hot import ThirtySixKrHotScraper
from .arxiv_ai import ArxivAIScraper
from .openai_blog import OpenAIBlogScraper
from .deepmind_blog import DeepMindBlogScraper
from .nvidia_blog import NVIDIABlogScraper
from .hackernews import HackerNewsScraper

# 所有信号源抓取器（无需VPN）
ALL_SIGNAL_SCRAPERS = [
    GithubTrendingScraper,   # GitHub Trending
    SSPAIScraper,            # 少数派 - 产品、效率、科技
    ThirtySixKrScraper,      # 36氪快讯 - 科技创业资讯
    ThirtySixKrHotScraper,   # 36氪热榜 - 热门创业融资文章
    ITHomeScraper,           # IT之家 - 科技新闻、产品发布
    TMTPostScraper,          # 钛媒体 - 科技商业深度分析
    ArxivAIScraper,          # arXiv AI论文 - 前沿研究
    OpenAIBlogScraper,       # OpenAI Blog - 官方模型发布
    DeepMindBlogScraper,     # DeepMind Blog - Google AI前沿
    NVIDIABlogScraper,       # NVIDIA Blog - 算力、Agent实践
    HackerNewsScraper,       # Hacker News - 海外开发者社区
]
