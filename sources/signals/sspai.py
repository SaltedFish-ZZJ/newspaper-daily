"""少数派 (sspai.com) 热门文章爬虫 - 产品、效率、科技"""

import requests
import re
from .base import BaseSignalScraper, Signal


class SSPAIScraper(BaseSignalScraper):
    """少数派热门文章爬虫 - 产品、效率、科技"""

    def __init__(self):
        super().__init__("少数派")
        self.base_url = "https://sspai.com"
        self.api_url = "https://sspai.com/api/v1/article/index/page/get?limit=20&offset=0&created_at=0&sort=recommend_to_home_at"

    def scrape(self):
        signals = []

        # 方法1：尝试API
        try:
            headers = self.headers.copy()
            headers["Referer"] = "https://sspai.com/"
            
            resp = requests.get(self.api_url, headers=headers, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                articles = data.get("data", [])
                
                for article in articles:
                    title = article.get("title", "")
                    article_id = article.get("id", "")
                    summary = article.get("summary", "")
                    author = article.get("author", {}).get("nickname", "")
                    url = f"https://sspai.com/post/{article_id}"
                    
                    # 提取标签
                    tags = []
                    for tag in article.get("tags", []):
                        if isinstance(tag, dict):
                            tags.append(tag.get("title", ""))
                    
                    if title:
                        signals.append(Signal(
                            title=title,
                            url=url,
                            source="少数派",
                            description=summary[:100] if summary else "",
                            tags=tags + ["少数派"],
                            score=0,
                            extra={"author": author}
                        ))
                
                if signals:
                    print(f"  少数派API: 获取 {len(signals)} 篇文章")
                    return signals
        except Exception as e:
            print(f"  少数派API失败: {e}")

        # 方法2：网页抓取
        try:
            soup = self.fetch_page("https://sspai.com/")
            if not soup:
                return signals

            # 提取文章链接
            links = soup.find_all("a", href=re.compile(r"/post/\d+"))
            seen = set()

            for link in links[:20]:
                href = link.get("href", "")
                title = link.get_text(strip=True)

                if href in seen or not title or len(title) < 5:
                    continue
                seen.add(href)

                full_url = f"{self.base_url}{href}" if href.startswith("/") else href
                signals.append(Signal(
                    title=title,
                    url=full_url,
                    source="少数派",
                    description="",
                    tags=["少数派"],
                    score=0,
                    extra={}
                ))

            if signals:
                print(f"  少数派网页: 获取 {len(signals)} 篇文章")

        except Exception as e:
            print(f"  少数派网页抓取失败: {e}")

        return signals
