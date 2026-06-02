"""NVIDIA AI Blog 抓取器 - 算力、Agent、部署实践"""

import xml.etree.ElementTree as ET
import re
from .base import BaseSignalScraper, Signal


class NVIDIABlogScraper(BaseSignalScraper):
    """NVIDIA AI博客抓取器"""

    def __init__(self):
        super().__init__("NVIDIA AI Blog")
        self.rss_url = "https://developer.nvidia.com/blog/category/ai-platforms/feed/"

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
            ns = {"atom": "http://www.w3.org/2005/Atom"}

            # 支持RSS 2.0和Atom两种格式
            items = root.findall(".//item")
            if not items:
                items = root.findall("atom:entry", ns)

            for item in items[:15]:
                title = item.findtext("title", "").strip() or item.findtext("atom:title", "", ns).strip()
                link_elem = item.find("link")
                if link_elem is not None:
                    link = (link_elem.get("href") or link_elem.text or "").strip()
                else:
                    link = item.findtext("atom:link", "", ns).strip()
                desc = item.findtext("description", "").strip() or item.findtext("atom:summary", "", ns).strip()
                pub_date = item.findtext("pubDate", "").strip() or item.findtext("atom:updated", "", ns).strip()

                if title and link:
                    summary = self.clean_html(desc)[:200]
                    signals.append(Signal(
                        title=title,
                        url=link,
                        source="NVIDIA",
                        description=summary,
                        tags=["AI工程", "NVIDIA", "算力"],
                        score=0,
                        extra={"pub_date": pub_date}
                    ))

            print(f"[{self.name}] 获取 {len(signals)} 篇")

        except Exception as e:
            print(f"[{self.name}] 抓取失败: {e}")

        return signals
