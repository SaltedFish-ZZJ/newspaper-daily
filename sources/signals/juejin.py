"""掘金 (juejin.cn) 热门文章爬虫 - 国内可访问"""

import requests
import re
import json
from datetime import datetime
from .base import BaseSignalScraper, Signal


class JuejinScraper(BaseSignalScraper):
    """掘金热门文章爬虫 - 国内直接访问"""

    def __init__(self):
        super().__init__("掘金")
        self.base_url = "https://juejin.cn"

    def scrape(self):
        signals = []

        # 网页抓取方式
        try:
            soup = self.fetch_page("https://juejin.cn/hot/articles")
            if not soup:
                return signals

            # 掘金是SPA，尝试从script标签找数据
            script_tags = soup.find_all("script")
            for script in script_tags:
                if script.string and "article_id" in script.string:
                    # 提取文章ID和标题
                    matches = re.findall(r'"article_id":"(\d+)".*?"title":"([^"]+)"', script.string)
                    if not matches:
                        matches = re.findall(r'"content_id":"(\d+)".*?"title":"([^"]+)"', script.string)

                    for article_id, title in matches[:20]:
                        title = title.replace("\\u002F", "/").replace("\\n", "").replace("\\r", "")
                        url = f"https://juejin.cn/post/{article_id}"

                        signals.append(Signal(
                            title=title,
                            url=url,
                            source="掘金",
                            description="",
                            tags=["掘金", "技术"],
                            score=0,
                            extra={}
                        ))

                    if signals:
                        break

            # 备用：从链接提取
            if not signals:
                links = soup.find_all("a", href=re.compile(r"/post/\w+"))
                seen = set()
                for link in links:
                    href = link.get("href", "")
                    title = link.get_text(strip=True)
                    if title and len(title) > 5 and href not in seen:
                        seen.add(href)
                        full_url = f"https://juejin.cn{href}" if href.startswith("/") else href
                        signals.append(Signal(
                            title=title,
                            url=full_url,
                            source="掘金",
                            description="",
                            tags=["掘金", "技术"],
                            score=0,
                            extra={}
                        ))

            print(f"  掘金: 获取 {len(signals)} 篇文章")

        except Exception as e:
            print(f"  掘金抓取失败: {e}")

        return signals