from typing import List
from .base import BaseScraper, Article
import config


class JiaoyuScraper(BaseScraper):
    """中国教育报抓取器"""
    
    def __init__(self):
        super().__init__("中国教育报")
    
    def scrape(self) -> List[Article]:
        """抓取首页文章"""
        articles = []
        
        soup = self.fetch_page(config.JIAOYU_URL)
        if not soup:
            return articles
        
        # 查找文章链接 - 带有 class="tit1" 或 "tit2" 的元素
        # 以及 data-homeTitle 属性的链接
        seen_titles = set()
        
        # 方法1：查找带 title 属性的链接
        for link in soup.find_all("a", href=True):
            href = link.get("href", "")
            title = link.get("title", "").strip()
            
            if not title:
                title = link.get_text(strip=True)
            
            # 过滤
            if not title or len(title) < 6:
                continue
            if title in seen_titles:
                continue
            if not href.startswith("http"):
                continue
            if "jyb.cn" not in href:
                continue
            # 跳过导航
            if any(x in title for x in ["登录", "注册", "首页", "综合", "学前", "基教", "高教", "职教"]):
                continue
            
            seen_titles.add(title)
            articles.append(Article(
                title=title,
                url=href,
                source=self.name
            ))
        
        # 限制总数量
        articles = articles[:config.MAX_ARTICLES]
        
        # 抓取文章内容
        print(f"[{self.name}] 正在抓取文章内容...")
        articles = self.fetch_articles_with_content(
            articles, 
            max_content=config.MAX_CONTENT_ARTICLES
        )
        
        return articles
