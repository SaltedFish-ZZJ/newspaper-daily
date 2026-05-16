import xml.etree.ElementTree as ET
from typing import List
from .base import BaseScraper, Article
import config


class PeopleScraper(BaseScraper):
    """人民日报抓取器（RSS方式）"""
    
    def __init__(self):
        super().__init__("人民日报")
    
    def parse_rss(self, xml_text: str, channel_name: str) -> List[Article]:
        """解析RSS XML"""
        articles = []
        try:
            root = ET.fromstring(xml_text)
            for item in root.iter("item"):
                title = item.findtext("title", "").strip()
                link = item.findtext("link", "").strip()
                pub_date = item.findtext("pubDate", "").strip()
                description = item.findtext("description", "").strip()
                
                if title and link:
                    # 清理HTML标签，提取纯文本摘要
                    from bs4 import BeautifulSoup
                    desc_soup = BeautifulSoup(description, "lxml")
                    summary = desc_soup.get_text()[:200].strip()
                    
                    articles.append(Article(
                        title=title,
                        url=link,
                        source=self.name,
                        summary=summary,
                        pub_date=pub_date,
                        category=channel_name
                    ))
        except ET.ParseError as e:
            print(f"[{self.name}] RSS解析错误: {e}")
        return articles
    
    def scrape(self) -> List[Article]:
        """抓取所有频道的RSS"""
        all_articles = []
        
        for channel_name, rss_url in config.PEOPLE_CHANNELS.items():
            print(f"[{self.name}] 正在抓取 {channel_name} 频道...")
            
            text = self.fetch_text(rss_url)
            if text:
                articles = self.parse_rss(text, channel_name)
                all_articles.extend(articles)
                print(f"  -> 获取 {len(articles)} 篇文章")
            else:
                print(f"  -> 获取失败")
        
        # 限制总数量
        all_articles = all_articles[:config.MAX_ARTICLES]
        
        # 抓取文章内容
        print(f"[{self.name}] 正在抓取文章内容...")
        all_articles = self.fetch_articles_with_content(
            all_articles, 
            max_content=config.MAX_CONTENT_ARTICLES
        )
        
        return all_articles
