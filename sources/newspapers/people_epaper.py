import time
from .base import BaseScraper, Article
from datetime import datetime
import re
from typing import List, Dict
from bs4 import BeautifulSoup
import requests


class PeopleEpaperScraper(BaseScraper):
    """人民日报电子报抓取器"""
    
    # 要闻版面（1-7版）
    FRONT_PAGE_SECTIONS = [1, 2, 3, 4, 5, 6, 7]
    
    # 科技类关键词，用于从其他版面筛选
    TECH_KEYWORDS = [
        '人工智能', 'AI', '互联网', '科技', '数字化', '大数据', 
        '区块链', '云计算', '5G', '物联网', '芯片', '半导体',
        '机器人', '智能制造', '数字经济', '网络安全', '数据安全',
        '量子计算', '新能源', '新材料', '生物技术', '航天',
        '卫星', '5G', '6G', '元宇宙', '虚拟现实', '增强现实',
        '自动驾驶', '智慧城市', '数字孪生', '边缘计算',
        '开源', '算法', '算力', '数据中心', '云服务'
    ]
    
    def __init__(self):
        super().__init__("人民日报电子报")
        self.base_url = "https://paper.people.com.cn/rmrb/pc/"
        self.today = datetime.now().strftime("%Y%m%d")
        
    def _build_section_url(self, section_num: int) -> str:
        """构建版面URL"""
        date_part = datetime.now().strftime("%Y%m%d")
        return f"{self.base_url}layout/{date_part[:6]}/{date_part[6:]}/node_{section_num:02d}.html"
    
    def _build_article_url(self, relative_path: str) -> str:
        """构建文章完整URL"""
        if relative_path.startswith("../../../"):
            # 相对路径处理
            path = relative_path.replace("../../../", "")
            return f"{self.base_url}{path}"
        elif relative_path.startswith("/"):
            return f"https://paper.people.com.cn{relative_path}"
        else:
            return f"{self.base_url}{relative_path}"
    
    def _get_section_articles(self, soup: BeautifulSoup, section_name: str) -> List[Dict]:
        """从版面页面提取文章信息"""
        articles = []
        
        # 查找文章链接，通常在特定的div或列表中
        # 根据测试结果，文章链接在带有特定class的a标签中
        article_links = soup.select('a[href*="content_"]')
        
        for link in article_links:
            title = link.get_text(strip=True)
            href = link.get('href', '')
            
            if title and href:
                # 过滤掉非中文标题（可能是编码错误）
                import re
                if not re.search(r'[\u4e00-\u9fff]', title):
                    continue
                
                articles.append({
                    'title': title,
                    'url': self._build_article_url(href),
                    'section': section_name
                })
        
        # 去重
        seen_titles = set()
        unique_articles = []
        for article in articles:
            if article['title'] not in seen_titles:
                seen_titles.add(article['title'])
                unique_articles.append(article)
        
        return unique_articles
    
    def _get_article_content(self, url: str) -> str:
        """获取文章正文"""
        try:
            resp = requests.get(url, headers=self.headers, timeout=10)
            # 智能编码检测
            if resp.encoding and 'gb' in resp.encoding.lower():
                resp.encoding = 'gbk'
            elif resp.encoding and 'utf' in resp.encoding.lower():
                resp.encoding = 'utf-8'
            else:
                resp.encoding = resp.apparent_encoding or 'utf-8'
            
            if resp.status_code != 200:
                return ""
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # 提取正文，人民日报电子报通常使用特定的class
            content_div = soup.select_one('.txt_con, .article_content, .content')
            if content_div:
                # 移除不需要的标签
                for tag in content_div.select('script, style, .editor, .share, .related'):
                    tag.decompose()
                text = content_div.get_text(strip=True, separator='\n')
            else:
                # 备用方案：尝试从所有p标签提取
                paragraphs = soup.select('p')
                if paragraphs:
                    text = '\n'.join(p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True))
                else:
                    return ""
            
            # 清理内容：移除开头的固定头部信息和尾部重复
            lines = text.split('\n')
            cleaned_lines = []
            skip_header = True

            # 星期几的英文缩写（人民日报电子报头部常泄露这些）
            day_names = {'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun',
                         'Monday', 'Tuesday', 'Wednesday', 'Thursday',
                         'Friday', 'Saturday', 'Sunday'}

            for line in lines:
                line = line.strip()
                if not line:
                    continue

                # 跳过开头的固定信息
                if skip_header:
                    if ('第' in line and '版' in line) or '本版新闻' in line or '人民日报' in line:
                        continue
                    # 跳过星期几泄露
                    if line in day_names or any(line.startswith(d) for d in day_names):
                        continue
                    # 跳过日期格式如 "2026年06月03日" 或 "06月03日"
                    if re.match(r'^(\d{4}年)?\d{1,2}月\d{1,2}日$', line):
                        continue
                    skip_header = False

                cleaned_lines.append(line)

            # 去除尾部重复：人民日报版次信息块会重复正文
            final_lines = []
            for i, line in enumerate(cleaned_lines):
                # 版次信息块的起始标记
                if re.match(r'^第.{1,3}版[：:]', line) or line.startswith('本版责编'):
                    break
                final_lines.append(line)

            # 段落级去重：如果正文后半段跟前半段重复，截掉
            result = '\n'.join(final_lines)
            if len(result) > 200:
                # 取中间位置附近做检查
                mid = len(result) // 2
                # 找后半段是否有跟前半段重复的大段文字
                for check_len in [100, 80, 60]:
                    if mid + check_len <= len(result):
                        snippet = result[mid:mid+check_len]
                        first_occurrence = result.find(snippet)
                        if first_occurrence != -1 and first_occurrence < mid - 20:
                            # 找到了重复，截到第一次出现位置 + 该段长度
                            result = result[:first_occurrence + check_len].rstrip()
                            break

            return result
            
        except Exception as e:
            print(f"    获取文章内容失败: {e}")
            return ""
    
    def _is_tech_article(self, title: str, content: str = "") -> bool:
        """判断是否为科技类文章"""
        text = f"{title} {content}".lower()
        
        for keyword in self.TECH_KEYWORDS:
            if keyword.lower() in text:
                return True
        return False
    
    def scrape(self) -> List[Article]:
        """抓取人民日报电子报（主报+海外版）"""
        articles = []
        
        print(f"[人民日报电子报] 正在抓取 {self.today} 的报纸...")
        
        # 定义要抓取的两个链接
        target_urls = [
            ("人民日报主报", f"https://paper.people.com.cn/rmrb/pc/layout/{self.today[:6]}/{self.today[6:]}/node_01.html"),
            ("人民日报海外版", f"https://paper.people.com.cn/rmrbhwb/pc/layout/{self.today[:6]}/{self.today[6:]}/node_01.html")
        ]
        
        for source_type, base_url in target_urls:
            print(f"\n  -> 抓取{source_type}: {base_url}")
            
            # 抓取主页（node_01.html）
            soup = self.fetch_page(base_url)
            if not soup:
                print(f"    无法访问 {base_url}")
                continue
            
            # 获取版面上的所有文章链接
            section_articles = self._get_section_articles(soup, source_type)
            print(f"    找到 {len(section_articles)} 篇文章")
            
            # 获取每篇文章的内容
            for article_info in section_articles[:5]:  # 限制每个版本5篇
                print(f"    -> 抓取: {article_info['title'][:30]}...")
                
                content = self._get_article_content(article_info['url'])
                time.sleep(1)  # 请求间隔
                
                articles.append(Article(
                    title=article_info['title'],
                    url=article_info['url'],
                    source="人民日报",
                    content=content,
                    category=source_type,
                    pub_date=datetime.now().strftime("%Y-%m-%d")
                ))
            
            # 如果是主报，继续抓取其他版面（2-7版）
            if source_type == "人民日报主报":
                for section_num in range(2, 8):
                    section_url = f"https://paper.people.com.cn/rmrb/pc/layout/{self.today[:6]}/{self.today[6:]}/node_{section_num:02d}.html"
                    print(f"  -> 抓取第{section_num:02d}版: {section_url}")
                    
                    soup = self.fetch_page(section_url)
                    if not soup:
                        continue
                    
                    section_articles = self._get_section_articles(soup, f"{section_num:02d}版")
                    print(f"    找到 {len(section_articles)} 篇文章")
                    
                    # 只抓取每版1篇
                    for article_info in section_articles[:1]:
                        print(f"    -> 抓取: {article_info['title'][:30]}...")
                        
                        content = self._get_article_content(article_info['url'])
                        time.sleep(1)
                        
                        articles.append(Article(
                            title=article_info['title'],
                            url=article_info['url'],
                            source="人民日报",
                            content=content,
                            category=f"{section_num:02d}版",
                            pub_date=datetime.now().strftime("%Y-%m-%d")
                        ))
        
        print(f"[人民日报电子报] 抓取完成，共 {len(articles)} 篇文章")
        return articles