"""Hacker News 抓取器 - 海外AI开发者社区"""

import xml.etree.ElementTree as ET
import re
from .base import BaseSignalScraper, Signal


class HackerNewsScraper(BaseSignalScraper):
    """Hacker News抓取器"""

    def __init__(self):
        super().__init__("Hacker News")
        self.rss_url = "https://hnrss.org/newest?points=50"

    def clean_html(self, text):
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def scrape(self):
        signals = []
        try:
            resp = self.fetch_text(self.rss_url)
            if not resp:
                return signals

            root = ET.fromstring(resp)
            channel = root.find("channel")
            if channel is None:
                return signals

            for item in channel.findall("item")[:20]:
                title = item.findtext("title", "").strip()
                link = item.findtext("link", "").strip()
                desc = item.findtext("description", "").strip()
                pub_date = item.findtext("pubDate", "").strip()

                if title and link:
                    summary = self.clean_html(desc)[:200]
                    signals.append(Signal(
                        title=title,
                        url=link,
                        source="HackerNews",
                        description=summary,
                        tags=["海外社区", "HackerNews"],
                        score=0,
                        extra={"pub_date": pub_date}
                    ))

            print(f"[{self.name}] 获取 {len(signals)} 条")

        except Exception as e:
            print(f"[{self.name}] 抓取失败: {e}")

        return signals
