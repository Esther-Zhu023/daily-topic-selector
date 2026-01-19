#!/usr/bin/env python3
"""
生成收藏精选索引（跨周累积）
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict

SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "shared"))

from path_utils import get_state_file_path, get_starred_index_path

STATE_FILE = get_state_file_path()

def load_state():
    """加载state.json"""
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def categorize_article(article):
    """根据文章内容自动分类"""
    title = article.get("title", "").lower()
    url = article.get("url", "").lower()
    source = article.get("source", "")

    # AI技术类
    if any(kw in title for kw in ["llm", "transformer", "model", "audio", "sam", "gpt", "claude", "gemini"]):
        return "🤖 AI技术前沿"

    # 创业商业类
    if any(kw in title for kw in ["builder", "startup", "business", "revenue", "bootstrapped"]):
        return "💼 AI创业与商业"

    # 工程哲学类
    if any(kw in title for kw in ["senior", "job", "machine", "philosophy", "don't"]):
        return "💡 工程哲学与职业思考"

    # 设计工具类
    if any(kw in title for kw in ["design", "manus", "tool"]):
        return "🎨 AI产品与设计"

    # 历史经典类
    if any(kw in title for kw in ["1990", "photoshop", "source code", "history"]):
        return "🏛️ 技术历史与经典"

    # 实用工具类
    if any(kw in title for kw in ["show hn", "html", "png", "gym", "stronk"]):
        return "🛠️ 实用工具"

    # 默认分类
    return "📚 其他精选"

def generate_starred_index():
    """生成收藏精选索引"""
    state = load_state()

    # 筛选所有收藏文章
    starred_articles = [a for a in state["seen_articles"] if a.get("status") == "starred"]

    if not starred_articles:
        print("  ⚠️  没有收藏文章")
        return

    # 按分类分组
    by_category = defaultdict(list)
    for article in starred_articles:
        category = categorize_article(article)
        by_category[category].append(article)

    # 生成markdown
    content = []
    content.append("# ⭐️ 收藏精选\n")
    content.append("> 📚 不限时间的永久收藏")
    content.append("> 🎯 值得深读、反复品味的文章")
    content.append(f"> 🔄 最后更新: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n")
    content.append("---\n")

    # 分类优先级
    category_order = [
        "🤖 AI技术前沿",
        "💼 AI创业与商业",
        "🎨 AI产品与设计",
        "💡 工程哲学与职业思考",
        "🏛️ 技术历史与经典",
        "🛠️ 实用工具",
        "📚 其他精选"
    ]

    # 按分类输出
    for category in category_order:
        if category not in by_category:
            continue

        articles = by_category[category]
        content.append(f"\n## {category}\n")

        for article in articles:
            title = article.get("title", "Untitled")
            url = article.get("url", "")
            source = article.get("source", "Unknown")
            discovered = article.get("discovered_at", "")

            # 格式化收藏时间
            if discovered:
                try:
                    dt = datetime.fromisoformat(discovered.replace('+00:00', ''))
                    time_str = dt.strftime("%Y-%m-%d")
                except:
                    time_str = discovered[:10]
            else:
                time_str = "未知"

            content.append(f"### {title}")
            content.append(f"- **URL**: {url}")
            content.append(f"- **来源**: {source}")
            content.append(f"- **收藏时间**: {time_str}")
            content.append("")

    content.append("\n---\n")
    content.append(f"\n## 📊 统计\n")
    content.append(f"- **总收藏**: {len(starred_articles)} 篇")
    content.append(f"- **分类分布**:")
    for category in category_order:
        if category in by_category:
            count = len(by_category[category])
            content.append(f"  - {category}: {count}篇")

    content.append(f"\n---\n")
    content.append(f"\n**生成时间**: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    content.append("**更新频率**: 每次运行采集脚本时自动更新")

    # 写入文件
    index_file = get_starred_index_path()
    index_file.parent.mkdir(parents=True, exist_ok=True)

    with open(index_file, "w", encoding="utf-8") as f:
        f.write("\n".join(content))

    print(f"✅ 生成收藏索引: {index_file}")
    print(f"   共 {len(starred_articles)} 篇收藏")

    # 分类统计
    if by_category:
        print(f"\n   📊 分类分布:")
        for category in category_order:
            if category in by_category:
                count = len(by_category[category])
                print(f"      {category}: {count}篇")

if __name__ == "__main__":
    try:
        generate_starred_index()
    except Exception as e:
        print(f"\n❌ 生成失败: {e}")
        import traceback
        traceback.print_exc()
