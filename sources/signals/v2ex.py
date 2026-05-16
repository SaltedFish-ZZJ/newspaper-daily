"""
V2EX 抓取器
抓取V2EX酷工作/创意/技术板块，发现需求信号

注意：V2EX在国内网络可能无法访问，需要开启VPN
"""
import re
from typing import List
from .base import BaseSignalScraper, Signal


class V2exScraper(BaseSignalScraper):
    """V2EX 抓取器（需要VPN）"""

    def __init__(self):
        super().__init__("V2EX")
        self.base_url = "https://www.v2ex.com"
        # 要抓取的板块
        self.sections = {
            "酷工作": "/go/jobs",
            "创意": "/go/create",
            "技术": "/go/programming",
        }

    def scrape(self) -> List[Signal]:
        """抓取V2EX各板块"""
        signals = []

        for section_name, path in self.sections.items():
            print(f"[{self.name}] 正在抓取 {section_name}...")
            url = self.base_url + path

            soup = self.fetch_page(url)
            if not soup:
                print(f"[{self.name}] ⚠️ 无法访问 {section_name}，可能需要开启VPN")
                continue

            # 解析帖子列表
            items = soup.select(".cell.item")
            count = 0

            for item in items:
                try:
                    title_elem = item.select_one(".item_title a")
                    if not title_elem:
                        continue

                    title = title_elem.get_text(strip=True)
                    href = title_elem.get("href", "")
                    if not href.startswith("http"):
                        href = self.base_url + href

                    # 获取回复数
                    count_elem = item.select_one(".count_livid")
                    reply_count = 0
                    if count_elem:
                        try:
                            reply_count = int(count_elem.get_text(strip=True))
                        except ValueError:
                            pass

                    signals.append(Signal(
                        title=title,
                        url=href,
                        source="v2ex",
                        description="",
                        tags=[section_name],
                        score=reply_count,
                        extra={"section": section_name, "replies": reply_count}
                    ))
                    count += 1
                except Exception:
                    continue

            print(f"[{self.name}] {section_name}: {count} 个话题")

        print(f"[{self.name}] 共获取 {len(signals)} 个信号")
        return signals
