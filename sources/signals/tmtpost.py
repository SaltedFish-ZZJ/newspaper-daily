"""
钛媒体 热门文章爬虫 - 国内可访问
"""

import requests
import re
import json
from .base import BaseSignalScraper, Signal


class TMTPostScraper(BaseSignalScraper):
    """钛媒体热门文章爬虫 - 国内直接访问"""

    def __init__(self):
        super().__init__("钛媒体")
        self.base_url = "https://www.tmtpost.com"
        self.api_url = "https://api.tmtpost.com/v1/posts"

    def scrape(self):
        signals = []

        # 网页抓取方式
        try:
            soup = self.fetch_page(self.base_url)
            if not soup:
                return signals

            # 查找文章ID
            article_ids = []
            
            # 从链接中提取文章ID
            all_links = soup.find_all("a", href=True)
            for link in all_links:
                href = link.get("href", "")
                # 钛媒体文章链接：https://www.tmtpost.com/1234567.html 或 https://www.tmtpost.com/1234567
                match = re.match(r"https://www\.tmtpost\.com/(\d+)(?:\.html)?", href)
                if match:
                    article_ids.append(match.group(1))

            # 去重并限制数量
            article_ids = list(set(article_ids))[:5]  # 只取前5篇，避免超时

            # 获取文章详情
            for article_id in article_ids:
                try:
                    detail_url = f"{self.api_url}/{article_id}"
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                        'app_version': '3.0.0',  # 添加app_version头
                        'Content-Type': 'application/json'
                    }
                    resp = requests.get(detail_url, headers=headers, timeout=5)

                    if resp.status_code == 200:
                        data = resp.json()
                        if data.get("data"):
                            article = data["data"]
                            title = article.get("title", "")
                            url = f"{self.base_url}/{article_id}"
                            summary = article.get("summary", "")

                            if title:
                                signals.append(Signal(
                                    title=title,
                                    url=url,
                                    source="钛媒体",
                                    description=summary[:200],
                                    tags=["科技", "商业"],
                                    score=0,
                                    extra={"article_id": article_id}
                                ))
                except Exception as e:
                    continue

            print(f"  钛媒体: 获取 {len(signals)} 篇文章")

        except Exception as e:
            print(f"  钛媒体抓取失败: {e}")

        return signals