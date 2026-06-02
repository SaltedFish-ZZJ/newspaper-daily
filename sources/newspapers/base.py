import requests
from bs4 import BeautifulSoup
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import time
import re
import config


RSS_DATE_FORMATS = [
    "%a, %d %b %Y %H:%M:%S %z",   # RFC 822: Thu, 17 May 2026 00:00:00 +0800
    "%a, %d %b %Y %H:%M:%S %Z",   # RFC 822: Thu, 17 May 2026 00:00:00 GMT
    "%Y-%m-%dT%H:%M:%S%z",         # ISO 8601: 2026-05-17T00:00:00+0800
    "%Y-%m-%dT%H:%M:%SZ",          # ISO 8601 UTC: 2026-05-17T00:00:00Z
    "%Y-%m-%d",                     # 简单日期: 2026-05-17
]


def parse_rss_date(date_str: str) -> Optional[datetime]:
    """解析RSS日期字符串，支持多种格式"""
    for fmt in RSS_DATE_FORMATS:
        try:
            return datetime.strptime(date_str.strip(), fmt)
        except ValueError:
            continue
    return None


def is_article_fresh(pub_date: str) -> bool:
    """判断文章是否在RSS_MAX_AGE_DAYS天内"""
    if not pub_date:
        return True  # 没有日期信息的保留
    parsed = parse_rss_date(pub_date)
    if parsed is None:
        return True  # 解析失败的保留
    age_days = (datetime.now().date() - parsed.date()).days
    return age_days <= config.RSS_MAX_AGE_DAYS


@dataclass
class Article:
    """文章数据结构"""
    title: str
    url: str
    source: str
    summary: str = ""
    content: str = ""
    pub_date: str = ""
    category: str = ""
    ai_insights: Optional[Dict[str, Any]] = None  # AI生成的套利视角


class BaseScraper:
    """报纸抓取器基类"""
    
    def __init__(self, name: str):
        self.name = name
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
    
    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """获取页面内容"""
        try:
            resp = requests.get(
                url, 
                headers=self.headers, 
                timeout=config.REQUEST_TIMEOUT
            )
            resp.encoding = resp.apparent_encoding
            if resp.status_code == 200:
                return BeautifulSoup(resp.text, "html.parser")
        except Exception as e:
            print(f"[{self.name}] 获取失败 {url}: {e}")
        return None
    
    def fetch_text(self, url: str) -> Optional[str]:
        """获取原始HTML文本"""
        try:
            resp = requests.get(
                url, 
                headers=self.headers, 
                timeout=config.REQUEST_TIMEOUT
            )
            resp.encoding = resp.apparent_encoding
            if resp.status_code == 200:
                return resp.text
        except Exception as e:
            print(f"[{self.name}] 获取失败 {url}: {e}")
        return None
    
    def scrape(self) -> List[Article]:
        """子类实现此方法"""
        raise NotImplementedError
    
    def extract_article_content(self, url: str) -> str:
        """提取文章详情页的正文内容"""
        soup = self.fetch_page(url)
        if not soup:
            return ""
        
        content = ""
        
        # 常见的文章内容容器选择器
        content_selectors = [
            # 人民日报系列
            '.article_content', '.content', '#ozoom', '.text_con',
            # 北京日报/新京报
            '.detail_content', '.article-detail-content', '.articleContent',
            # 中国教育报
            '.TRS_Editor', '.article-content', '.article_body',
            # 通用选择器
            'article', '.post-content', '.entry-content', '.main-content',
            '#content', '.content-wrap', '.article-body'
        ]
        
        # 尝试各种选择器
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                for elem in elements:
                    # 移除脚本和样式标签
                    for script in elem.find_all(['script', 'style', 'iframe', 'ins']):
                        script.decompose()
                    
                    # 提取文本
                    text = elem.get_text(separator='\n', strip=True)
                    if len(text) > len(content):
                        content = text
                if content:
                    break
        
        # 如果上面的选择器都没找到，尝试找最长的文本块
        if not content or len(content) < 50:
            all_paragraphs = soup.find_all('p')
            paragraphs = []
            for p in all_paragraphs:
                text = p.get_text(strip=True)
                if len(text) > 30:  # 过滤太短的段落
                    paragraphs.append(text)
            if paragraphs:
                content = '\n'.join(paragraphs)
        
        # 清理内容
        if content:
            # 需要过滤的无关内容关键词
            noise_patterns = [
                # 社交分享按钮
                '点赞', '+1', '微博', '微信', '分享到', '收藏',
                # 交互元素
                '我要评论', '登录', '注册', '评论区', '发表评论',
                # 网站导航
                '热点', '相关推荐', '相关新闻', '推荐阅读', '延伸阅读',
                '上一篇', '下一篇', '返回顶部',
                # 页脚信息（人民日报系列）
                '人民日报社概况', '关于人民网', '报社招聘', '招聘英才',
                '广告服务', '合作加盟', '版权服务', '数据服务',
                '网站声明', '网站律师', '信息保护', '联系我们',
                '违法和不良信息举报电话', '举报邮箱', '服务邮箱',
                # 许可证和版权
                '互联网新闻信息服务许可证', '增值电信业务经营许可证',
                '广播电视节目制作经营许可证', '网络文化经营许可证',
                '网络出版服务许可证', '京ICP', '京公网安备',
                '版权所有', '未经书面授权', 'Copyright',
                # 其他常见噪音
                '责任编辑', '本文来源', '原文链接', '扫一扫',
                '二维码', 'APP下载', '客户端', '订阅'
            ]
            
            # 按行处理，过滤包含噪音关键词的行
            lines = content.split('\n')
            cleaned_lines = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # 检查是否包含噪音关键词
                is_noise = False
                for noise in noise_patterns:
                    if noise in line:
                        is_noise = True
                        break
                
                if not is_noise and len(line) > 1:
                    cleaned_lines.append(line)
            
            content = '\n\n'.join(cleaned_lines)
            
            # 最终清理
            content = re.sub(r'\n{3,}', '\n\n', content)
            content = re.sub(r' {2,}', ' ', content)
            content = content.strip()
        
        return content
    
    def fetch_articles_with_content(self, articles: List[Article], max_content: int = 10) -> List[Article]:
        """为文章列表抓取内容（限制数量以控制速度）"""
        result = []
        for i, article in enumerate(articles):
            if i >= max_content:
                # 超过数量的文章只保留标题和URL
                result.append(article)
                continue
            
            print(f"    -> 抓取内容: {article.title[:30]}...")
            content = self.extract_article_content(article.url)
            article.content = content
            
            if content:
                # 生成摘要（取前200字）
                article.summary = content[:200].strip()
                if len(content) > 200:
                    article.summary += "..."
            
            result.append(article)
            
            # 添加延迟避免被限制
            if i < len(articles) - 1:
                time.sleep(config.REQUEST_DELAY)
        
        return result
