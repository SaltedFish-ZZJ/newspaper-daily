"""
生成实体索引页面
创建人物、地点、机构的汇总页面，列出所有提及该实体的文章
"""

import os
from datetime import datetime
from typing import List, Dict
from collections import defaultdict


class EntityIndex:
    """实体索引管理器"""
    
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        self.entity_dir = os.path.join(output_dir, "entities")
        os.makedirs(self.entity_dir, exist_ok=True)
        
        # 存储实体信息
        # {entity_name: {"type": "person", "articles": [...]}}
        self.entities = defaultdict(lambda: {"type": "", "articles": []})
    
    def add_article_entities(self, article_info: dict, entities: dict):
        """添加文章的实体信息"""
        # 人物
        for person in entities.get("persons", []):
            self.entities[person]["type"] = "👤 人物"
            self.entities[person]["articles"].append(article_info)
        
        # 地点
        for location in entities.get("locations", []):
            self.entities[location]["type"] = "📍 地点"
            self.entities[location]["articles"].append(article_info)
        
        # 机构
        for org in entities.get("organizations", []):
            self.entities[org]["type"] = "🏢 机构"
            self.entities[org]["articles"].append(article_info)
    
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
        lines.append("## 📰 相关报道")
        lines.append("")
        
        # 按日期分组
        by_date = defaultdict(list)
        for article in entity_info["articles"]:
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
            # 生成页面内容
            content = self.generate_entity_page(entity_name, entity_info)
            
            # 保存文件
            safe_name = "".join(c if c.isalnum() else "_" for c in entity_name)
            filename = f"{safe_name}.md"
            filepath = os.path.join(self.entity_dir, filename)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            
            saved_files.append(filepath)
        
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
            by_type[info["type"]].append((name, len(info["articles"])))
        
        for entity_type, entities in sorted(by_type.items()):
            lines.append(f"## {entity_type}")
            lines.append("")
            # 按文章数排序
            for name, count in sorted(entities, key=lambda x: x[1], reverse=True):
                safe_name = "".join(c if c.isalnum() else "_" for c in name)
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


# 测试
if __name__ == "__main__":
    test_dir = "D:\\Obsidian_Work\\Vault\\news"
    index = EntityIndex(test_dir)
    
    # 模拟添加文章
    article_info = {
        "source": "人民日报",
        "title": "习近平同塔吉克斯坦总统拉赫蒙会谈",
        "url": "https://example.com/1",
        "date": "2026-05-13"
    }
    entities = {
        "persons": ["习近平", "拉赫蒙"],
        "locations": ["北京", "塔吉克斯坦"],
        "organizations": ["新华社"]
    }
    
    index.add_article_entities(article_info, entities)
    
    # 保存
    files = index.save_all_entity_pages()
    index.save_index_page()
    
    print(f"生成了 {len(files)} 个实体页面")
