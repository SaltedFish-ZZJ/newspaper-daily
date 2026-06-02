"""arXiv AI论文抓取器 - 直接RSS，无需VPN"""

import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import List
from .base import BaseSignalScraper, Signal
import config


# AI相关的arXiv分类
AI_CATEGORIES = {
    "cs.AI": "人工智能",
    "cs.LG": "机器学习",
    "cs.CL": "计算语言学/NLP",
    "cs.CV": "计算机视觉",
    "cs.NE": "神经与进化计算",
}


class ArxivAIScraper(BaseSignalScraper):
    """arXiv AI论文抓取器"""

    def __init__(self):
        super().__init__("arXiv AI论文")
        self.max_age_days = getattr(config, 'RSS_MAX_AGE_DAYS', 7)

    def parse_rss_date(self, date_str: str):
        """解析RSS日期"""
        formats = [
            "%a, %d %b %Y %H:%M:%S %z",
            "%a, %d %b %Y %H:%M:%S %Z",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%d",
        ]
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue
        return None

    def scrape_category(self, category: str, category_name: str) -> List[Signal]:
        """抓取单个分类的RSS"""
        signals = []
        rss_url = f"https://rss.arxiv.org/rss/{category}"

        try:
            resp = requests.get(rss_url, headers=self.headers, timeout=30)
            if resp.status_code != 200:
                print(f"  [{category_name}] HTTP {resp.status_code}")
                return signals

            root = ET.fromstring(resp.text)
            now = datetime.now().date()

            for item in root.iter("item"):
                title = item.findtext("title", "").strip()
                link = item.findtext("link", "").strip()
                pub_date = item.findtext("pubDate", "").strip()
                description = item.findtext("description", "").strip()

                # 日期过滤
                if pub_date:
                    parsed = self.parse_rss_date(pub_date)
                    if parsed:
                        age = (now - parsed.date()).days
                        if age > self.max_age_days:
                            continue

                # 清理描述
                desc_clean = description.replace("\n", " ").strip()[:200]

                if title and link:
                    signals.append(Signal(
                        title=title,
                        url=link,
                        source="arXiv",
                        description=desc_clean,
                        tags=["AI论文", category_name, category],
                        score=0,
                        extra={
                            "category": category,
                            "category_name": category_name,
                            "pub_date": pub_date,
                        }
                    ))

                # 每个分类最多30篇
                if len(signals) >= 30:
                    break

            print(f"  [{category_name}] 获取 {len(signals)} 篇论文")

        except Exception as e:
            print(f"  [{category_name}] 抓取失败: {e}")

        return signals

    def scrape(self) -> List[Signal]:
        """抓取所有AI相关分类"""
        all_signals = []
        seen_titles = set()

        for category, name in AI_CATEGORIES.items():
            signals = self.scrape_category(category, name)
            for s in signals:
                if s.title not in seen_titles:
                    seen_titles.add(s.title)
                    all_signals.append(s)

        print(f"[{self.name}] 共获取 {len(all_signals)} 篇AI论文")
        return all_signals
