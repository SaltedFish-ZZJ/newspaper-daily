"""求是网抓取器 - 抓取所有栏目（除图书），只抓当天文章"""

import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List
import time
from .base import BaseScraper, Article


# 所有栏目（除图书）
QS_CHANNELS = {
    "政治": "politics",
    "经济": "economy",
    "文化": "culture",
    "社会": "society",
    "党建": "cpc",
    "科技": "science",
    "生态": "zoology",
    "国防": "defense",
    "国际": "international",
}


class QSCraper(BaseScraper):
    """求是网抓取器"""

    def __init__(self):
        super().__init__("求是")
        self.base_url = "http://www.qstheory.cn"

    def get_today_articles(self, channel_name: str, channel_path: str) -> List[dict]:
        """从栏目列表页获取当天文章链接"""
        url = f"{self.base_url}/{channel_path}/index.htm"
        today = datetime.now().strftime("%Y%m%d")
        articles = []

        try:
            resp = requests.get(url, headers=self.headers, timeout=15)
            if resp.status_code != 200:
                print(f"  [{channel_name}] HTTP {resp.status_code}")
                return articles

            # 显式指定UTF-8编码
            resp.encoding = "utf-8"

            # 提取所有文章链接
            # 格式: ../20260522/26a417ffe53f4a3b98997b7ec1f896d0/c.html
            pattern = r'\.\./(\d{8})/([a-f0-9]+)/c\.html'
            matches = re.findall(pattern, resp.text)

            for date_str, article_id in matches:
                if date_str == today:
                    article_url = f"{self.base_url}/{date_str}/{article_id}/c.html"
                    articles.append({
                        "url": article_url,
                        "date": date_str,
                        "id": article_id,
                        "channel": channel_name,
                    })

            print(f"  [{channel_name}] 找到 {len(articles)} 篇今日文章")

        except Exception as e:
            print(f"  [{channel_name}] 列表页抓取失败: {e}")

        return articles

    def fetch_article(self, article_info: dict) -> Article:
        """抓取单篇文章详情"""
        url = article_info["url"]
        channel = article_info["channel"]

        try:
            resp = requests.get(url, headers=self.headers, timeout=15)
            if resp.status_code != 200:
                return None

            # 显式指定UTF-8编码
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "html.parser")

            # 标题
            title_tag = soup.find("h1")
            title = title_tag.get_text(strip=True) if title_tag else ""

            # 元信息
            publish_date = ""
            keywords = ""
            description = ""
            for meta in soup.find_all("meta"):
                name = meta.get("name", "")
                content = meta.get("content", "")
                if name == "publishdate":
                    publish_date = content
                elif name == "keywords":
                    keywords = content
                elif name == "description":
                    description = content

            # 正文
            content_div = soup.find(class_="content_text")
            if content_div:
                # 移除脚本和样式
                for tag in content_div.find_all(["script", "style"]):
                    tag.decompose()
                content = content_div.get_text(separator="\n", strip=True)
            else:
                content = ""

            # 摘要
            summary = content[:300].strip()
            if len(content) > 300:
                summary += "..."

            if title:
                return Article(
                    title=title,
                    url=url,
                    source=self.name,
                    summary=summary,
                    content=content,
                    pub_date=publish_date,
                    category=channel,
                )

        except Exception as e:
            print(f"    文章抓取失败: {e}")

        return None

    def scrape(self) -> List[Article]:
        """抓取求是网所有栏目当天文章"""
        all_articles = []
        seen_urls = set()
        today = datetime.now().strftime("%Y%m%d")

        print(f"[{self.name}] 开始抓取，日期: {today}")

        for channel_name, channel_path in QS_CHANNELS.items():
            print(f"\n[{self.name}] 正在抓取 {channel_name} 栏目...")

            # 获取当天文章链接
            article_list = self.get_today_articles(channel_name, channel_path)

            for article_info in article_list:
                if article_info["url"] in seen_urls:
                    continue

                article = self.fetch_article(article_info)
                if article:
                    seen_urls.add(article.url)
                    all_articles.append(article)
                    print(f"    ✓ {article.title[:30]}...")

                # 延迟避免被限制
                time.sleep(0.3)

        print(f"\n[{self.name}] 共抓取 {len(all_articles)} 篇文章")
        return all_articles
