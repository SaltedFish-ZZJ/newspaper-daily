"""DeepMind Blog 抓取器 - Google AI前沿研究"""

import xml.etree.ElementTree as ET
import re
from .base import BaseSignalScraper, Signal


class DeepMindBlogScraper(BaseSignalScraper):
    """DeepMind官方博客抓取器"""

    def __init__(self):
        super().__init__("DeepMind Blog")
        self.rss_url = "https://deepmind.google/blog/rss.xml"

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

            for item in channel.findall("item")[:15]:
                title = item.findtext("title", "").strip()
                link = item.findtext("link", "").strip()
                desc = item.findtext("description", "").strip()
                pub_date = item.findtext("pubDate", "").strip()

                if title and link:
                    summary = self.clean_html(desc)[:200]
                    signals.append(Signal(
                        title=title,
                        url=link,
                        source="DeepMind",
                        description=summary,
                        tags=["AI官方", "DeepMind", "Google"],
                        score=0,
                        extra={"pub_date": pub_date}
                    ))

            print(f"[{self.name}] 获取 {len(signals)} 篇")

        except Exception as e:
            print(f"[{self.name}] 抓取失败: {e}")

        return signals
