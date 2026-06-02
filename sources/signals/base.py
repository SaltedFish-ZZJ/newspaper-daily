"""
信号源基类
"""
import requests
from bs4 import BeautifulSoup
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict
import time
import config


@dataclass
class Signal:
    """机会信号数据结构"""
    title: str
    url: str
    source: str  # 来源（github/v2ex/producthunt等）
    description: str = ""
    tags: List[str] = field(default_factory=list)
    score: float = 0.0  # 原始热度分数（stars/upvotes等）
    created_at: str = ""
    extra: Dict = field(default_factory=dict)  # 额外信息


class BaseSignalScraper:
    """信号源抓取器基类"""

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

    def fetch_json(self, url: str) -> Optional[dict]:
        """获取JSON数据（用于API）"""
        try:
            resp = requests.get(
                url,
                headers=self.headers,
                timeout=config.REQUEST_TIMEOUT
            )
            if resp.status_code == 200:
                return resp.json()
        except Exception as e:
            print(f"[{self.name}] API请求失败 {url}: {e}")
        return None

    def fetch_text(self, url: str) -> Optional[str]:
        """获取原始文本（用于RSS等）"""
        try:
            resp = requests.get(
                url,
                headers=self.headers,
                timeout=config.REQUEST_TIMEOUT
            )
            if resp.status_code == 200:
                return resp.text
        except Exception as e:
            print(f"[{self.name}] 获取失败 {url}: {e}")
        return None

    def scrape(self) -> List[Signal]:
        """子类实现此方法"""
        raise NotImplementedError
