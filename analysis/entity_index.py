"""
实体索引页面生成器（增强版）
- 自动追踪实体共现关系（A和B出现在同一篇文章 → A↔B关联）
- 跨天累积数据（不覆盖旧数据，只追加新文章）
- 生成"常见共现实体"段落，支持Obsidian图谱可视化
"""

import os
import json
import re
from datetime import datetime
from typing import List, Dict
from collections import defaultdict


class EntityIndex:
    """实体索引管理器（增强版）"""

    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        self.entity_dir = os.path.join(output_dir, "entities")
        self.data_file = os.path.join(self.entity_dir, "_entity_data.json")
        os.makedirs(self.entity_dir, exist_ok=True)

        # 实体数据：{name: {"type": str, "articles": [...], "co_occur": {other: count}}}
        self.entities = defaultdict(lambda: {"type": "", "articles": [], "co_occur": {}})

        # 加载已有数据（跨天累积）
        self._load_existing_data()

    def _load_existing_data(self):
        """加载已有的实体数据，实现跨天累积"""
        if not os.path.exists(self.data_file):
            # JSON不存在，尝试从markdown文件恢复
            self._recover_from_markdown()
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            for name, info in data.items():
                self.entities[name]["type"] = info.get("type", "")
                self.entities[name]["articles"] = info.get("articles", [])
                self.entities[name]["co_occur"] = info.get("co_occur", {})

            # 清理超过30天的旧文章
            from datetime import timedelta
            cutoff = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

            for name in self.entities:
                self.entities[name]["articles"] = [
                    a for a in self.entities[name]["articles"]
                    if a.get("date", "") >= cutoff
                ]

        except (json.JSONDecodeError, KeyError) as e:
            print(f"  ⚠️ 实体数据加载失败，重新开始: {e}")
            self._recover_from_markdown()
            return

        # 如果共现数据为空，从已有文章推导共现关系
        has_cooccur = any(info.get("co_occur") for info in self.entities.values())
        if not has_cooccur and self.entities:
            self._rebuild_cooccurrence()

    def _rebuild_cooccurrence(self):
        """从已有文章数据推导共现关系"""
        # 构建 URL → 实体列表 的反向索引
        url_to_entities = defaultdict(set)
        for name, info in self.entities.items():
            for article in info.get("articles", []):
                url = article.get("url", "")
                if url:
                    url_to_entities[url].add(name)

        # 从共现关系推导
        for url, entity_set in url_to_entities.items():
            entity_list = list(entity_set)
            for i, a in enumerate(entity_list):
                for b in entity_list[i + 1:]:
                    if a != b:
                        self.entities[a]["co_occur"][b] = \
                            self.entities[a]["co_occur"].get(b, 0) + 1
                        self.entities[b]["co_occur"][a] = \
                            self.entities[b]["co_occur"].get(a, 0) + 1

        co_count = sum(1 for info in self.entities.values() if info.get("co_occur"))
        print(f"  📊 从已有文章推导了 {co_count} 个实体的共现关系")

    def _recover_from_markdown(self):
        """从已有的实体markdown文件恢复文章数据"""
        import re

        if not os.path.exists(self.entity_dir):
            return

        recovered = 0
        for filename in os.listdir(self.entity_dir):
            if not filename.endswith('.md') or filename.startswith('_'):
                continue

            # 从文件名还原实体名
            entity_name = filename[:-3]  # 去掉 .md
            filepath = os.path.join(self.entity_dir, filename)

            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()

                # 解析类型
                type_match = re.search(r'\*\*类型\*\*:\s*(.+)', content)
                if type_match:
                    entity_type = type_match.group(1).strip()
                else:
                    continue

                # 解析文章链接: - [title](url) - source
                articles = []
                for match in re.finditer(r'-\s+\[([^\]]+)\]\(([^)]+)\)\s*-\s*(.+)', content):
                    title, url, source = match.groups()
                    # 尝试从上下文提取日期
                    date_match = re.search(r'###\s+(\d{4}-\d{2}-\d{2})', content[:match.start()])
                    date = date_match.group(1) if date_match else "未知日期"

                    articles.append({
                        "title": title.strip(),
                        "url": url.strip(),
                        "source": source.strip(),
                        "date": date
                    })

                if articles:
                    self.entities[entity_name]["type"] = entity_type
                    self.entities[entity_name]["articles"] = articles
                    recovered += 1

            except Exception:
                continue

        if recovered > 0:
            print(f"  📄 从 markdown 文件恢复了 {recovered} 个实体的数据")
            # 恢复后推导共现关系
            self._rebuild_cooccurrence()

    def _save_data(self):
        """保存实体数据到JSON（供下次运行加载）"""
        data = {}
        for name, info in self.entities.items():
            data[name] = {
                "type": info["type"],
                "articles": info["articles"],
                "co_occur": info["co_occur"]
            }

        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_article_entities(self, article_info: dict, entities: dict):
        """添加文章的实体信息，并追踪共现关系"""
        article_url = article_info.get("url", "")
        article_date = article_info.get("date", "")

        # 收集本篇文章涉及的所有实体
        all_in_article = []

        # 人物
        for person in entities.get("persons", []):
            self.entities[person]["type"] = "👤 人物"
            self._add_article_if_new(person, article_info)
            all_in_article.append(person)

        # 地点
        for location in entities.get("locations", []):
            self.entities[location]["type"] = "📍 地点"
            self._add_article_if_new(location, article_info)
            all_in_article.append(location)

        # 机构
        for org in entities.get("organizations", []):
            self.entities[org]["type"] = "🏢 机构"
            self._add_article_if_new(org, article_info)
            all_in_article.append(org)

        # 追踪共现关系：同一篇文章中的实体两两关联
        for i, entity_a in enumerate(all_in_article):
            for entity_b in all_in_article[i + 1:]:
                if entity_a != entity_b:
                    self.entities[entity_a]["co_occur"][entity_b] = \
                        self.entities[entity_a]["co_occur"].get(entity_b, 0) + 1
                    self.entities[entity_b]["co_occur"][entity_a] = \
                        self.entities[entity_b]["co_occur"].get(entity_a, 0) + 1

    def _add_article_if_new(self, entity_name: str, article_info: dict):
        """只添加不重复的文章（按URL去重）"""
        url = article_info.get("url", "")
        for existing in self.entities[entity_name]["articles"]:
            if existing.get("url") == url:
                return
        self.entities[entity_name]["articles"].append(article_info)

    def generate_entity_page(self, entity_name: str, entity_info: dict) -> str:
        """生成单个实体的页面"""
        lines = []
        lines.append(f"# {entity_name}")
        lines.append("")
        lines.append(f"**类型**: {entity_info['type']}")
        lines.append(f"**相关文章数**: {len(entity_info['articles'])}")
        lines.append("")
        lines.append("---")
        lines.append("")

        # 共现实体（按共现次数排序，取前10）
        co_occur = entity_info.get("co_occur", {})
        if co_occur:
            sorted_co = sorted(co_occur.items(), key=lambda x: x[1], reverse=True)[:10]
            lines.append("## 🔗 常见共现实体")
            lines.append("")
            for other_name, count in sorted_co:
                lines.append(f"- [[{other_name}]] ({count}次)")
            lines.append("")
            lines.append("---")
            lines.append("")

        # 相关报道（按日期分组，去重）
        lines.append("## 📰 相关报道")
        lines.append("")

        by_date = defaultdict(list)
        seen_urls = set()
        for article in entity_info["articles"]:
            url = article.get("url", "")
            if url in seen_urls:
                continue
            seen_urls.add(url)
            date = article.get("date", "未知日期")
            by_date[date].append(article)

        for date in sorted(by_date.keys(), reverse=True):
            lines.append(f"### {date}")
            lines.append("")
            for article in by_date[date]:
                source = article.get("source", "")
                title = article.get("title", "")
                url = article.get("url", "")
                lines.append(f"- [{title}]({url}) - {source}")
            lines.append("")

        return "\n".join(lines)

    def save_all_entity_pages(self):
        """保存所有实体页面"""
        saved_files = []

        for entity_name, entity_info in self.entities.items():
            # 跳过空实体
            if not entity_info["articles"]:
                continue

            content = self.generate_entity_page(entity_name, entity_info)

            # 文件名：保留中文，只替换不安全字符
            safe_name = re.sub(r'[<>:"/\\|?*]', '_', entity_name)
            filename = f"{safe_name}.md"
            filepath = os.path.join(self.entity_dir, filename)

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)

            saved_files.append(filepath)

        # 保存原始数据（供下次运行加载）
        self._save_data()

        return saved_files

    def generate_index_page(self) -> str:
        """生成实体索引总页面"""
        lines = []
        lines.append("# 📊 实体索引")
        lines.append("")
        lines.append(f"**更新时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        lines.append("")
        lines.append("---")
        lines.append("")

        # 按类型分组
        by_type = defaultdict(list)
        for name, info in self.entities.items():
            if info["articles"]:
                by_type[info["type"]].append((name, len(info["articles"])))

        for entity_type, entities in sorted(by_type.items()):
            lines.append(f"## {entity_type}")
            lines.append("")
            for name, count in sorted(entities, key=lambda x: x[1], reverse=True):
                lines.append(f"- [[{name}]] ({count}篇)")
            lines.append("")

        return "\n".join(lines)

    def save_index_page(self):
        """保存索引页面"""
        content = self.generate_index_page()
        filepath = os.path.join(self.entity_dir, "_index.md")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath
