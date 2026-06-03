"""
跨天文章去重模块
通过记录已处理文章的URL和标题哈希，避免重复抓取和AI分析
"""
import os
import json
import hashlib
from datetime import datetime, timedelta

DEDUP_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output", "dedup_history.json")

# 保留最近 14 天的记录
MAX_HISTORY_DAYS = 14


def load_dedup_history() -> dict:
    """
    加载去重历史
    返回: {"urls": {"url": "date"}, "title_hashes": {"hash": "date"}}
    """
    if not os.path.exists(DEDUP_FILE):
        return {"urls": {}, "title_hashes": {}}

    try:
        with open(DEDUP_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # 清理过期记录
        cutoff = (datetime.now() - timedelta(days=MAX_HISTORY_DAYS)).strftime("%Y-%m-%d")
        data["urls"] = {k: v for k, v in data.get("urls", {}).items() if v >= cutoff}
        data["title_hashes"] = {k: v for k, v in data.get("title_hashes", {}).items() if v >= cutoff}
        return data
    except (json.JSONDecodeError, KeyError):
        return {"urls": {}, "title_hashes": {}}


def save_dedup_history(history: dict):
    """保存去重历史"""
    os.makedirs(os.path.dirname(DEDUP_FILE), exist_ok=True)
    with open(DEDUP_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def title_hash(title: str) -> str:
    """生成标题的哈希值（去除空白和标点后）"""
    import re
    # 去除空白和常见标点，只保留文字和数字
    cleaned = re.sub(r'[\s　.,;:!?、。，；：！？\-—…\'\"""''（）()\[\]【】]', '', title)
    return hashlib.md5(cleaned.encode("utf-8")).hexdigest()[:16]


def is_duplicate(title: str, url: str, history: dict) -> bool:
    """
    判断文章是否已处理过
    匹配条件：URL 完全相同 或 标题哈希相同
    """
    today = datetime.now().strftime("%Y-%m-%d")

    # URL 去重
    if url and url in history.get("urls", {}):
        return True

    # 标题哈希去重（处理 URL 变化但内容相同的情况）
    th = title_hash(title)
    if th in history.get("title_hashes", {}):
        return True

    return False


def mark_processed(title: str, url: str, history: dict):
    """标记文章为已处理"""
    today = datetime.now().strftime("%Y-%m-%d")

    if url:
        history.setdefault("urls", {})[url] = today

    th = title_hash(title)
    history.setdefault("title_hashes", {})[th] = today


def dedup_articles(articles: list, history: dict) -> tuple:
    """
    对文章列表进行跨天去重
    返回: (去重后的文章列表, 新文章数量, 重复文章数量)
    """
    unique = []
    new_count = 0
    dup_count = 0

    for article in articles:
        if is_duplicate(article.title, article.url, history):
            dup_count += 1
        else:
            unique.append(article)
            mark_processed(article.title, article.url, history)
            new_count += 1

    return unique, new_count, dup_count
