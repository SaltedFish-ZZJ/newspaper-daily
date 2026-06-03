"""
工人日报抓取器 - HTML解析方式
网站: https://www.workercn.cn (中工网)
"""
import re
from html import unescape
from datetime import datetime
from typing import List
from .base import BaseScraper, Article


class WorkersScraper(BaseScraper):
    """工人日报抓取器"""

    def __init__(self):
        super().__init__("工人日报")
        self.base_url = "https://www.workercn.cn"
        self.news_url = f"{self.base_url}/news/"

    def clean_html(self, html_text):
        """清理HTML标签，保留纯文本"""
        if not html_text:
            return ""
        text = re.sub(r'<[^>]+>', '', html_text)
        text = unescape(text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def scrape(self) -> List[Article]:
        """抓取工人日报新闻"""
        articles = []
        today = datetime.now().strftime("%Y-%m-%d")
        print(f"[{self.name}] 正在抓取 {today}...")

        # 1. 从新闻首页获取今日文章
        text = self.fetch_text(self.news_url)
        if text:
            articles.extend(self.parse_news_list(text, today))

        # 2. 从报纸版面获取
        paper_url = f"{self.base_url}/papers/grrb/index.html"
        text = self.fetch_text(paper_url)
        if text:
            articles.extend(self.parse_paper(text, today))

        # 去重
        seen = set()
        unique = []
        for a in articles:
            if a.title not in seen and a.url:  # 跳过没有URL的文章
                seen.add(a.title)
                unique.append(a)

        # 抓取文章正文
        if unique:
            print(f"[{self.name}] 正在抓取文章内容...")
            unique = self.fetch_articles_with_content(unique, max_content=10)

        print(f"[{self.name}] 成功抓取 {len(unique)} 篇文章")
        return unique

    def parse_news_list(self, text, today):
        """解析新闻列表页"""
        articles = []
        # 匹配格式: href="//www.workercn.cn/c/2026-05-14/8801476.shtml"
        pattern = r'href="[^"]*?/c/(\d{4}-\d{2}-\d{2})/(\d+)\.shtml"[^>]*>([^<]+)</a>'
        matches = re.findall(pattern, text)

        seen = set()
        for date, nid, title in matches:
            title = title.strip()
            if title in seen or len(title) < 4 or date != today:
                continue
            seen.add(title)

            url = f"{self.base_url}/c/{date}/{nid}.shtml"
            articles.append(Article(
                title=title,
                url=url,
                source=self.name,
                summary="",
                content="",
                pub_date=date,
                category="新闻"
            ))

        print(f"  -> 新闻列表 获取 {len(articles)} 篇")
        return articles

    def parse_paper(self, text, today):
        """解析报纸版面页"""
        articles = []
        # 匹配报纸版面文章链接，同时捕获URL和标题
        pattern = r'href="([^"]*?/content/\d+\.shtml)"[^>]*>([^<]+)</a>'
        matches = re.findall(pattern, text)

        seen = set()
        for href, title in matches:
            title = title.strip()
            if title in seen or len(title) < 4:
                continue
            seen.add(title)

            # 构建完整URL
            if href.startswith("http"):
                url = href
            elif href.startswith("//"):
                url = "https:" + href
            elif href.startswith("/"):
                url = self.base_url + href
            else:
                url = f"{self.base_url}/{href}"

            articles.append(Article(
                title=title,
                url=url,
                source=self.name,
                summary="",
                content="",
                pub_date=today,
                category="报纸"
            ))

        print(f"  -> 报纸版面 获取 {len(articles)} 篇")
        return articles
