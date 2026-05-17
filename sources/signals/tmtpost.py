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

        try:
            # 方式1：直接调用文章列表API，更稳定
            list_signals = self._scrape_from_list_api()
            signals.extend(list_signals)

            # 方式2：首页补充（如果API失败）
            if len(signals) < 5:
                homepage_signals = self._scrape_from_homepage()
                # 补充不重复的文章
                existing_titles = {s.title for s in signals}
                for s in homepage_signals:
                    if s.title not in existing_titles:
                        signals.append(s)

            # 限制总数
            signals = signals[:25]

            print(f"  钛媒体: 获取 {len(signals)} 篇文章")

        except Exception as e:
            print(f"  钛媒体抓取失败: {e}")

        return signals

    def _scrape_from_list_api(self):
        """通过列表API获取文章"""
        signals = []
        list_url = "https://api.tmtpost.com/v1/posts/list"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Content-Type': 'application/json'
        }
        params = {"page": 1, "per_page": 20, "type": "latest"}

        try:
            resp = requests.get(list_url, headers=headers, params=params, timeout=10)
            if resp.status_code != 200:
                # 尝试备选API
                resp = requests.get(
                    "https://api.tmtpost.com/v1/posts",
                    headers=headers, params={"per_page": 20}, timeout=10
                )

            if resp.status_code == 200:
                data = resp.json()
                posts = data.get("data", data.get("items", []))
                if isinstance(posts, dict):
                    posts = posts.get("data", posts.get("items", []))

                for post in posts:
                    title = post.get("title", "")
                    if not title:
                        continue
                    post_id = post.get("id", post.get("post_id", ""))
                    url = f"{self.base_url}/{post_id}" if post_id else ""
                    summary = post.get("summary", "") or post.get("excerpt", "")

                    signals.append(Signal(
                        title=title,
                        url=url,
                        source="钛媒体",
                        description=summary[:200],
                        tags=["科技", "商业"],
                        score=0,
                        extra={"article_id": str(post_id)}
                    ))
        except Exception as e:
            print(f"  钛媒体API请求失败: {e}")

        return signals

    def _scrape_from_homepage(self):
        """从首页抓取文章（备用方案）"""
        signals = []
        soup = self.fetch_page(self.base_url)
        if not soup:
            return signals

        article_ids = []
        all_links = soup.find_all("a", href=True)
        for link in all_links:
            href = link.get("href", "")
            match = re.match(r"https://www\.tmtpost\.com/(\d+)(?:\.html)?", href)
            if match:
                article_ids.append(match.group(1))

        article_ids = list(set(article_ids))[:10]

        for article_id in article_ids:
            try:
                detail_url = f"{self.api_url}/{article_id}"
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'app_version': '3.0.0',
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
            except Exception:
                continue

        return signals