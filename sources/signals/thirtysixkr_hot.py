"""
36氪热榜 热门文章爬虫 - 国内可访问
"""

import requests
import re
import json
from datetime import datetime
from .base import BaseSignalScraper, Signal


class ThirtySixKrHotScraper(BaseSignalScraper):
    """36氪热榜爬虫 - 国内直接访问"""

    def __init__(self):
        super().__init__("36氪热榜")
        self.base_url = "https://36kr.com"
        self.api_url = "https://gateway.36kr.com/api/mis/nav/home/nav/rank/hot"

    def scrape(self):
        signals = []

        # API抓取方式
        try:
            data = {
                "partner_id": "wap",
                "param": {
                    "siteId": 1,
                    "platformId": 2
                },
                "timestamp": int(datetime.now().timestamp())
            }

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Content-Type': 'application/json',
                'Referer': 'https://36kr.com/'
            }

            resp = requests.post(self.api_url, json=data, headers=headers, timeout=10)
            if resp.status_code == 200:
                result = resp.json()
                if result.get("data", {}).get("hotRankList"):
                    articles = result["data"]["hotRankList"]

                    for article in articles:
                        template = article.get("templateMaterial", {})
                        title = template.get("widgetTitle", "")
                        item_id = article.get("itemId", "")
                        url = f"{self.base_url}/p/{item_id}" if item_id else ""

                        if title and url:
                            signals.append(Signal(
                                title=title,
                                url=url,
                                source="36氪热榜",
                                description="",
                                tags=["创业", "融资", "商业"],
                                score=0,
                                extra={"item_id": item_id}
                            ))

            print(f"  36氪热榜: 获取 {len(signals)} 篇文章")

        except Exception as e:
            print(f"  36氪热榜抓取失败: {e}")

        return signals