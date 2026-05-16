from typing import List
from .base import BaseScraper, Article
import config


class BeijingScraper(BaseScraper):
    """北京日报（新京报）抓取器"""
    
    def __init__(self):
        super().__init__("北京日报")
    
    def scrape_section(self, section_path: str, section_name: str) -> List[Article]:
        """抓取单个栏目"""
        articles = []
        url = config.BEIJING_URL + section_path
        
        soup = self.fetch_page(url)
        if not soup:
            return articles
        
        # 查找文章链接 - 新京报页面结构
        # 通常标题在 a 标签中，带有 class="title" 或在特定容器内
        links = soup.find_all("a", href=True)
        
        seen_titles = set()
        for link in links:
            href = link.get("href", "")
            title = link.get_text(strip=True)
            
            # 过滤条件
            if not title or len(title) < 8:
                continue
            if title in seen_titles:
                continue
            if not href.startswith("http") and not href.startswith("/"):
                continue
            # 跳过导航链接
            if any(x in title for x in ["首页", "视频", "深读", "公益", "专题", "登录", "注册"]):
                continue
            
            # 构建完整URL
            if href.startswith("/"):
                full_url = config.BEIJING_URL + href
            else:
                full_url = href
            
            # 只保留本站链接
            if "bjnews.com.cn" not in full_url:
                continue
            
            seen_titles.add(title)
            articles.append(Article(
                title=title,
                url=full_url,
                source=self.name,
                category=section_name
            ))
        
        return articles
    
    def scrape(self) -> List[Article]:
        """抓取所有栏目"""
        all_articles = []
        
        for section_name, section_path in config.BEIJING_SECTIONS.items():
            print(f"[{self.name}] 正在抓取 {section_name} 栏目...")
            articles = self.scrape_section(section_path, section_name)
            all_articles.extend(articles)
            print(f"  -> 获取 {len(articles)} 篇文章")
        
        # 去重
        seen = set()
        unique = []
        for a in all_articles:
            if a.title not in seen:
                seen.add(a.title)
                unique.append(a)
        
        # 限制总数量
        unique = unique[:config.MAX_ARTICLES]
        
        # 抓取文章内容
        print(f"[{self.name}] 正在抓取文章内容...")
        unique = self.fetch_articles_with_content(
            unique, 
            max_content=config.MAX_CONTENT_ARTICLES
        )
        
        return unique
