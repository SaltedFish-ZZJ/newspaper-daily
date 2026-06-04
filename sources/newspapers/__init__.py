from .beijing import BeijingScraper
from .jiaoyu import JiaoyuScraper
from .people_epaper import PeopleEpaperScraper
# from .cankao import CankaoScraper  # 暂停：参考消息 RSSHub 路由挂了（2026-06-04）
from .nanfang import NanfangScraper
from .zhongqing import ZhongqingScraper
from .workers import WorkersScraper
from .qiushi import QSCraper

# 所有报纸抓取器列表
ALL_NEWSPAPER_SCRAPERS = [
    BeijingScraper,       # 北京日报
    JiaoyuScraper,       # 中国教育报
    PeopleEpaperScraper, # 人民日报电子报
    # CankaoScraper,       # 参考消息（via RSSHub）- 暂停，等 RSSHub 修复
    NanfangScraper,      # 南方周末（via RSSHub）
    ZhongqingScraper,    # 中国青年报（HTML解析）
    WorkersScraper,      # 工人日报（HTML解析）
    QSCraper,            # 求是网（HTML解析）
]