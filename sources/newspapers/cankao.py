"""
参考消息抓取器 - 通过本地RSSHub获取
"""
import xml.etree.ElementTree as ET
import re
import time
from html import unescape
from typing import List
from .base import BaseScraper, Article, is_article_fresh
import config


class CankaoScraper(BaseScraper):
    """参考消息抓取器（本地RSSHub方式）"""
    
    def __init__(self):
        super().__init__("参考消息")
        self.rsshub_url = "http://localhost:1200/cankaoxiaoxi"

    def clean_html(self, html_text):
        """清理HTML标签，保留纯文本"""
        if not html_text:
            return ""
        # 去掉HTML标签
        text = re.sub(r'<[^>]+>', '', html_text)
        # 解码HTML实体
        text = unescape(text)
        # 去掉多余空白
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def scrape(self) -> List[Article]:
        """抓取参考消息RSS"""
        articles = []
        try:
            # 重试机制：RSSHub可能还在启动
            text = None
            for attempt in range(3):
                text = self.fetch_text(self.rsshub_url)
                if text:
                    break
                if attempt < 2:
                    print(f"[{self.name}] 重试中 ({attempt+1}/3)...")
                    time.sleep(3)

            if not text:
                print(f"[{self.name}] 连接失败 - 请确保RSSHub已启动（http://localhost:1200）")
                return articles

            root = ET.fromstring(text)
            dropped = 0

            for item in root.findall('.//item'):
                title = item.findtext('title', '').strip()
                url = item.findtext('link', '').strip()
                content_html = item.findtext('description', '')
                content = self.clean_html(content_html)
                pub_date = item.findtext('pubDate', '').strip()
                category = item.findtext('category', '').strip()

                # 日期过滤
                if not is_article_fresh(pub_date):
                    dropped += 1
                    continue

                # 生成摘要（前200字）
                summary = content[:200].strip()
                if len(content) > 200:
                    summary += "..."

                if title and len(content) > 20:
                    articles.append(Article(
                        title=title,
                        url=url,
                        source=self.name,
                        summary=summary,
                        content=content,
                        pub_date=pub_date,
                        category=category
                    ))

            print(f"[{self.name}] 成功抓取 {len(articles)} 篇文章")
            if dropped > 0:
                print(f"  -> 过滤掉 {dropped} 篇超过{config.RSS_MAX_AGE_DAYS}天的旧文章")

        except ET.ParseError as e:
            print(f"[{self.name}] RSS解析错误: {e}")
        except Exception as e:
            print(f"[{self.name}] 抓取失败: {e}")

        return articles
