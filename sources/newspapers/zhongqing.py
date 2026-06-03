"""
中国青年报抓取器 - HTML解析方式
网站: https://zqb.cyol.com
"""
import re
from html import unescape
from datetime import datetime
from typing import List
from .base import BaseScraper, Article


class ZhongqingScraper(BaseScraper):
    """中国青年报抓取器"""

    def __init__(self):
        super().__init__("中国青年报")
        self.base_url = "https://zqb.cyol.com"
        self.year_month = datetime.now().strftime("%Y%m")
        self.day = datetime.now().strftime("%d")
        self.today_display = datetime.now().strftime("%Y%m%d")
        # 版面列表
        self.sections = {
            "要闻": "node_01.html",
            "综合": "node_02.html",
            "教育": "node_03.html",
            "青年": "node_04.html",
            "文化": "node_05.html",
            "体育": "node_06.html",
            "国际": "node_07.html",
            "法治": "node_08.html",
        }

    def clean_html(self, html_text):
        """清理HTML标签，保留纯文本"""
        if not html_text:
            return ""
        text = re.sub(r'<[^>]+>', '', html_text)
        text = unescape(text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def extract_section_name(self, text):
        """从页面提取版面名称"""
        match = re.search(r'<title>([^<]+)</title>', text)
        if match:
            title = match.group(1).strip()
            # 通常格式: "中国青年报 - 第XX版: 版面名"
            if '：' in title:
                return title.split('：')[-1].strip()
            elif ':' in title:
                return title.split(':')[-1].strip()
        return ""

    def scrape_section(self, section_file, section_name):
        """抓取单个版面"""
        articles = []
        url = f"{self.base_url}/pc/layout/{self.year_month}/{self.day}/{section_file}"

        text = self.fetch_text(url)
        if not text:
            print(f"  -> {section_name} 获取失败")
            return articles

        # 提取文章链接和标题
        # 格式: href="../../../content/202605/14/content_425724.html"
        pattern = r'href="[^"]*?(content/\d{6}/\d+/content_\d+\.html)"[^>]*>([^<]+)</a>'
        matches = re.findall(pattern, text)

        seen = set()
        for path, title in matches:
            title = title.strip()
            if title in seen or len(title) < 4:
                continue
            seen.add(title)

            full_url = f"{self.base_url}/pc/{path}"
            articles.append(Article(
                title=title,
                url=full_url,
                source=self.name,
                summary="",
                content="",
                pub_date=datetime.now().strftime("%Y-%m-%d"),
                category=section_name
            ))

        print(f"  -> {section_name} 获取 {len(articles)} 篇")
        return articles

    def scrape(self) -> List[Article]:
        """抓取中国青年报"""
        all_articles = []
        print(f"[{self.name}] 正在抓取 {self.today_display}...")

        for section_name, section_file in self.sections.items():
            articles = self.scrape_section(section_file, section_name)
            all_articles.extend(articles)

        # 抓取文章正文
        if all_articles:
            print(f"[{self.name}] 正在抓取文章内容...")
            all_articles = self.fetch_articles_with_content(all_articles, max_content=10)

        print(f"[{self.name}] 成功抓取 {len(all_articles)} 篇文章")
        return all_articles
