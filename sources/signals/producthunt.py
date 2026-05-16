"""
Product Hunt 抓取器
抓取每日新品发布，发现创新产品和市场机会

注意：Product Hunt在国内网络可能被屏蔽，需要开启VPN
"""
from typing import List
from .base import BaseSignalScraper, Signal


class ProductHuntScraper(BaseSignalScraper):
    """Product Hunt 抓取器（需要VPN）"""

    def __init__(self):
        super().__init__("Product Hunt")
        self.base_url = "https://www.producthunt.com"

    def scrape(self) -> List[Signal]:
        """抓取Product Hunt首页"""
        signals = []

        soup = self.fetch_page(self.base_url)
        if not soup:
            print(f"[{self.name}] ⚠️ 无法访问，可能需要开启VPN")
            return signals

        # 检查是否被屏蔽（403状态码）
        if "403" in str(soup):
            print(f"[{self.name}] ⚠️ 网站返回403，需要开启VPN")
            return signals

        # 解析产品列表
        # Product Hunt使用React渲染，尝试多种选择器
        items = soup.select('[data-test="post-item"]')
        if not items:
            items = soup.select('div[class*="post"]')
        if not items:
            items = soup.select('a[href*="/posts/"]')

        for item in items:
            try:
                signal = self._parse_item(item)
                if signal:
                    signals.append(signal)
            except Exception:
                continue

        print(f"[{self.name}] 共获取 {len(signals)} 个产品")
        return signals

    def _parse_item(self, item) -> Signal:
        """解析单个产品条目"""
        # 标题和链接
        title_elem = item.select_one('a[href*="/posts/"]')
        if not title_elem:
            # 可能item本身就是链接
            if item.name == 'a' and '/posts/' in item.get('href', ''):
                title_elem = item
            else:
                return None

        title = title_elem.get_text(strip=True)
        href = title_elem.get("href", "")
        if not href.startswith("http"):
            href = self.base_url + href

        # 描述
        desc_elem = item.select_one('div[class*="tagline"]')
        if not desc_elem:
            desc_elem = item.select_one('span[class*="tagline"]')
        description = desc_elem.get_text(strip=True) if desc_elem else ""

        # 投票数
        vote_elem = item.select_one('div[class*="vote"]')
        votes = 0
        if vote_elem:
            try:
                vote_text = vote_elem.get_text(strip=True)
                votes = int(vote_text)
            except ValueError:
                pass

        return Signal(
            title=title,
            url=href,
            source="producthunt",
            description=description,
            tags=["product"],
            score=votes,
            extra={"votes": votes}
        )
