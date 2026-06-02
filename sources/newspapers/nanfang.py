"""
南方周末抓取器 - 通过本地RSSHub获取RSS
"""

import xml.etree.ElementTree as ET
import html
import re
import time
from typing import List
from .base import BaseScraper, Article, is_article_fresh
import config


class NanfangScraper(BaseScraper):
    """南方周末抓取器"""

    def __init__(self):
        super().__init__("南方周末")
        self.rsshub_base = "http://localhost:1200"
        # 南方周末频道列表
        self.channels = {
            "推荐": "/infzm/1",
            "时政": "/infzm/2",
            "经济": "/infzm/3",
            "社会": "/infzm/4",
            "文化": "/infzm/5",
        }

    def clean_html(self, raw_html: str) -> str:
        """清理HTML，提取纯文本"""
        text = html.unescape(raw_html)
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def parse_rss(self, xml_text: str, channel_name: str) -> List[Article]:
        """解析RSS XML，过滤超过指定天数的旧文章"""
        articles = []
        dropped = 0

        try:
            root = ET.fromstring(xml_text)
            for item in root.iter("item"):
                title = item.findtext("title", "").strip()
                link = item.findtext("link", "").strip()
                pub_date = item.findtext("pubDate", "").strip()
                description = item.findtext("description", "").strip()
                author = item.findtext("author", "").strip()

                if title and link:
                    # 日期过滤
                    if not is_article_fresh(pub_date):
                        dropped += 1
                        continue

                    summary = self.clean_html(description)[:300]

                    articles.append(Article(
                        title=title,
                        url=link,
                        source=self.name,
                        summary=summary,
                        content="",
                        pub_date=pub_date,
                        category=channel_name
                    ))
        except ET.ParseError as e:
            print(f"[{self.name}] RSS解析错误: {e}")

        if dropped > 0:
            print(f"  -> 过滤掉 {dropped} 篇超过{config.RSS_MAX_AGE_DAYS}天的旧文章")
        return articles

    def scrape(self) -> List[Article]:
        """抓取南方周末"""
        all_articles = []

        for channel_name, rss_path in self.channels.items():
            rss_url = self.rsshub_base + rss_path
            print(f"[{self.name}] 正在抓取 {channel_name} 频道...")

            # 重试机制：RSSHub可能还在启动
            text = None
            for attempt in range(3):
                text = self.fetch_text(rss_url)
                if text:
                    break
                if attempt < 2:
                    print(f"  -> 重试中 ({attempt+1}/3)...")
                    time.sleep(3)

            if text:
                articles = self.parse_rss(text, channel_name)
                all_articles.extend(articles)
                print(f"  -> 获取 {len(articles)} 篇")
            else:
                print(f"  -> 跳过 {channel_name}")

        print(f"[{self.name}] 成功抓取 {len(all_articles)} 篇文章")
        return all_articles
