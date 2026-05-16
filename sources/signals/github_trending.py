"""
GitHub Trending 抓取器
抓取每日热门仓库，发现技术趋势和机会
"""
import re
from typing import List
from .base import BaseSignalScraper, Signal


class GithubTrendingScraper(BaseSignalScraper):
    """GitHub Trending 抓取器"""

    def __init__(self):
        super().__init__("GitHub Trending")
        self.base_url = "https://github.com/trending"

    def scrape(self) -> List[Signal]:
        """抓取GitHub Trending页面"""
        signals = []

        # 抓取主页面
        soup = self.fetch_page(self.base_url)
        if not soup:
            print(f"[{self.name}] 无法访问GitHub Trending")
            return signals

        # 查找所有仓库条目
        articles = soup.select("article.Box-row")
        if not articles:
            print(f"[{self.name}] 未找到仓库条目，页面结构可能已变化")
            return signals

        for article in articles:
            try:
                signal = self._parse_article(article)
                if signal:
                    signals.append(signal)
            except Exception as e:
                print(f"[{self.name}] 解析条目失败: {e}")
                continue

        print(f"[{self.name}] 共获取 {len(signals)} 个热门仓库")
        return signals

    def _parse_article(self, article) -> Signal:
        """解析单个仓库条目"""
        # 仓库名称
        repo_link = article.select_one("h2 a")
        if not repo_link:
            return None

        repo_name = repo_link.get_text(strip=True).replace("\n", "").replace(" ", "")
        repo_url = "https://github.com" + repo_link.get("href", "")

        # 描述
        desc_elem = article.select_one("p")
        description = desc_elem.get_text(strip=True) if desc_elem else ""

        # 编程语言
        lang_elem = article.select_one("[itemprop='programmingLanguage']")
        language = lang_elem.get_text(strip=True) if lang_elem else ""

        # Stars总数
        stars_elem = article.select_one("a[href*='/stargazers']")
        total_stars = self._parse_number(stars_elem.get_text(strip=True)) if stars_elem else 0

        # 今日Stars
        today_elem = article.select_one("span.d-inline-block.float-sm-right")
        today_stars = 0
        if today_elem:
            text = today_elem.get_text(strip=True)
            match = re.search(r'([\d,]+)', text)
            if match:
                today_stars = int(match.group(1).replace(",", ""))

        # 构建信号
        tags = []
        if language:
            tags.append(language)

        return Signal(
            title=repo_name,
            url=repo_url,
            source="github",
            description=description,
            tags=tags,
            score=today_stars,  # 用今日stars作为热度分数
            extra={
                "total_stars": total_stars,
                "today_stars": today_stars,
                "language": language,
            }
        )

    def _parse_number(self, text: str) -> int:
        """解析数字（处理逗号分隔）"""
        text = text.strip().replace(",", "")
        try:
            return int(text)
        except ValueError:
            return 0


class GithubTrendingSince:
    """GitHub Trending 按时间过滤"""
    BASE_URL = "https://github.com/trending"

    @staticmethod
    def daily() -> str:
        return GithubTrendingSince.BASE_URL + "?since=daily"

    @staticmethod
    def weekly() -> str:
        return GithubTrendingSince.BASE_URL + "?since=weekly"

    @staticmethod
    def monthly() -> str:
        return GithubTrendingSince.BASE_URL + "?since=monthly"
