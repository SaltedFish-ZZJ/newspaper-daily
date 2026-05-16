"""
IT之家 热门文章爬虫 - 国内可访问
"""

import requests
import re
from bs4 import BeautifulSoup
from .base import BaseSignalScraper, Signal


class ITHomeScraper(BaseSignalScraper):
    """IT之家热门文章爬虫 - 国内直接访问"""

    def __init__(self):
        super().__init__("IT之家")
        self.base_url = "https://www.ithome.com"

    def scrape(self):
        signals = []

        # 网页抓取方式
        try:
            soup = self.fetch_page(self.base_url)
            if not soup:
                return signals

            # 查找文章链接
            all_links = soup.find_all("a", href=True)
            seen_urls = set()

            for link in all_links:
                href = link.get("href", "")
                # IT之家文章链接格式：https://www.ithome.com/0/123/456.htm
                if re.match(r"https://www\.ithome\.com/\d+/\d+/\d+\.htm", href):
                    title = link.get_text(strip=True)
                    if title and len(title) > 5 and href not in seen_urls:
                        seen_urls.add(href)
                        signals.append(Signal(
                            title=title,
                            url=href,
                            source="IT之家",
                            description="",
                            tags=["科技", "新闻"],
                            score=0,
                            extra={}
                        ))

            print(f"  IT之家: 获取 {len(signals)} 篇文章")

        except Exception as e:
            print(f"  IT之家抓取失败: {e}")

        return signals