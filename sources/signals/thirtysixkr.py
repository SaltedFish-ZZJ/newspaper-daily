"""36氪快讯爬虫 - 国内可访问"""

import requests
import re
import json
from datetime import datetime
from bs4 import BeautifulSoup
from .base import BaseSignalScraper, Signal


class ThirtySixKrScraper(BaseSignalScraper):
    """36氪快讯爬虫 - 科技创业资讯"""

    def __init__(self):
        super().__init__("36氪")
        self.base_url = "https://36kr.com"

    def scrape(self):
        signals = []

        # 尝试网页抓取
        try:
            soup = self.fetch_page("https://36kr.com/newsflashes")
            if not soup:
                return signals

            # 36氪是React SPA，尝试从script标签找数据
            script_tags = soup.find_all("script")
            for script in script_tags:
                if script.string and "newsflashId" in script.string:
                    # 提取新闻条目
                    items = re.findall(r'"newsflashId":(\d+),"title":"([^"]+)"', script.string)
                    for item_id, title in items[:30]:
                        title = title.replace("\\u002F", "/").replace("\\n", "")
                        url = f"https://36kr.com/newsflashes/{item_id}"
                        signals.append(Signal(
                            title=title,
                            url=url,
                            source="36氪",
                            description="",
                            tags=["36氪", "科技", "创业"],
                            score=0,
                            extra={"type": "newsflash"}
                        ))
                    if signals:
                        break

            # 备用：从链接提取
            if not signals:
                links = soup.find_all("a", href=re.compile(r"/newsflashes/\d+"))
                seen = set()
                for link in links:
                    href = link.get("href", "")
                    title = link.get_text(strip=True)
                    if title and len(title) > 5 and href not in seen:
                        seen.add(href)
                        full_url = f"{self.base_url}{href}" if href.startswith("/") else href
                        signals.append(Signal(
                            title=title,
                            url=full_url,
                            source="36氪",
                            description="",
                            tags=["36氪", "科技", "创业"],
                            score=0,
                            extra={"type": "newsflash"}
                        ))

            print(f"  36氪: 获取 {len(signals)} 条快讯")

        except Exception as e:
            print(f"  36氪抓取失败: {e}")

        return signals