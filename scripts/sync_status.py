#!/usr/bin/env python3
"""
同步素材状态：从Markdown索引读取emoji标记 → 更新state.json
"""

import json
import re
from pathlib import Path
from datetime import datetime, timezone

SCRIPT_DIR = Path(__file__).parent
import sys
sys.path.insert(0, str(SCRIPT_DIR / "shared"))

from path_utils import get_output_dir, get_state_file_path

# 使用统一的路径配置
INDEX_DIR = get_output_dir()
STATE_FILE = get_state_file_path()

# Emoji标记映射
STATUS_EMOJI = {
    "✅": "read",
    "⭐️": "starred",
    "⭐": "starred",
    "📒": "to_write",
    "❌": "skipped",
    "🔥": "urgent"
}

def load_state():
    """加载state.json"""
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_state(state):
    """保存state.json"""
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def parse_markdown_index(md_file):
    """
    解析markdown索引文件，提取emoji标记

    兼容两种格式：
    1. 旧格式：### Title\n- **URL**: https://...
    2. 新格式：### Source emoji\n- **标题**: ...\n- **链接**: https://...

    返回：{url: {"status": "read", "emojis": ["✅", "⭐️"]}}
    """
    article_status = {}

    with open(md_file, "r", encoding="utf-8") as f:
        content = f.read()

    # 匹配新格式：### Source emoji + - **链接**: URL
    pattern_new = r'### ([^\n]+)\n(?:.*?\n)*?- \*\*链接\*\*: (https?://[^\s\n]+)'

    # 匹配旧格式：### Title + - **URL**: URL
    pattern_old = r'### ([^\n]+)\n- \*\*URL\*\*: (https?://[^\n]+)'

    # 优先匹配新格式
    matches = re.findall(pattern_new, content, re.MULTILINE)

    # 如果没匹配到，尝试旧格式
    if not matches:
        matches = re.findall(pattern_old, content)

    for title_line, url in matches:
        # 清理URL（移除可能的markdown语法和尾随字符）
        url = url.strip().rstrip(')')

        # 提取emoji
        emojis = []
        status = "unread"  # 默认未读

        # 移除评分星星（⭐⭐⭐⭐⭐ 连续的）
        title_without_rating = re.sub(r'⭐{2,}', '', title_line)

        for emoji, status_name in STATUS_EMOJI.items():
            if emoji in title_without_rating:
                emojis.append(emoji)
                status = status_name
                # 优先级：to_write > starred > urgent > read > skipped
                if status == "to_write":
                    break

        if emojis:
            article_status[url] = {
                "status": status,
                "emojis": emojis,
                "title": re.sub(r'[✅⭐️⭐📒❌🔥]', '', title_line).strip()
            }

    return article_status

def sync_status_to_state():
    """
    同步状态：
    1. 读取所有markdown索引文件
    2. 解析emoji标记
    3. 更新state.json
    """
    print("🔄 同步素材状态...")

    # 加载state
    state = load_state()

    # 扩展seen_articles结构（添加status字段）
    for article in state["seen_articles"]:
        if "status" not in article:
            article["status"] = "unread"
        if "tags" not in article:
            article["tags"] = []

    # 读取所有markdown索引
    if not INDEX_DIR.exists():
        print(f"  ⚠️  索引目录不存在: {INDEX_DIR}")
        return

    md_files = list(INDEX_DIR.glob("*.md"))
    # 排除 ._ 开头的临时文件
    md_files = [f for f in md_files if not f.name.startswith("._")]
    
    if not md_files:
        print(f"  ⚠️  未找到markdown索引文件")
        return

    total_marked = 0

    for md_file in md_files:
        print(f"\n  📄 解析 {md_file.name}...")
        article_status = parse_markdown_index(md_file)

        if not article_status:
            print(f"    未找到标记的文章")
            continue

        # 更新state.json
        updated = 0
        for article in state["seen_articles"]:
            url = article["url"]
            if url in article_status:
                old_status = article.get("status", "unread")
                new_status = article_status[url]["status"]

                article["status"] = new_status
                article["status_updated_at"] = datetime.now(timezone.utc).isoformat()

                if old_status != new_status:
                    print(f"    ✓ {article['title'][:50]}: {old_status} → {new_status}")
                    updated += 1

        total_marked += len(article_status)
        print(f"    找到 {len(article_status)} 个标记，更新 {updated} 条状态")

    # 保存
    save_state(state)
    print(f"\n✅ 同步完成！共处理 {total_marked} 个标记")

    # 统计
    status_count = {}
    for article in state["seen_articles"]:
        status = article.get("status", "unread")
        status_count[status] = status_count.get(status, 0) + 1

    print(f"\n📊 状态统计:")
    for status, count in sorted(status_count.items(), key=lambda x: x[1], reverse=True):
        print(f"  {status}: {count}")

if __name__ == "__main__":
    try:
        sync_status_to_state()
    except Exception as e:
        print(f"\n❌ 同步失败: {e}")
        import traceback
        traceback.print_exc()
