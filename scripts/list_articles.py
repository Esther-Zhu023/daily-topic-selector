#!/usr/bin/env python3
"""
查询工具：列出不同状态的文章
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timezone

SCRIPT_DIR = Path(__file__).parent
STATE_FILE = SCRIPT_DIR.parent / "data" / "state.json"

EMOJI_MAP = {
    "read": "✅",
    "starred": "⭐️",
    "to_write": "📒",
    "skipped": "❌",
    "urgent": "🔥",
    "unread": ""
}

def load_state():
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def list_by_status(status=None, source=None, limit=None):
    """列出指定状态的文章"""
    state = load_state()

    # 筛选
    articles = state["seen_articles"]

    if status:
        articles = [a for a in articles if a.get("status", "unread") == status]

    if source:
        articles = [a for a in articles if a.get("source", "") == source]

    # 按时间倒序
    articles = sorted(articles, key=lambda x: x.get("discovered_at", ""), reverse=True)

    # 限制数量
    if limit:
        articles = articles[:limit]

    # 输出
    emoji = EMOJI_MAP.get(status, "")
    status_name = status if status else "所有"
    source_name = source if source else "所有源"

    print(f"\n{emoji} {status_name.upper()} 文章 ({source_name})")
    print(f"{'='*60}")

    if not articles:
        print("  无文章")
        return

    for i, article in enumerate(articles, 1):
        title = article.get("title", "Untitled")
        url = article.get("url", "")
        src = article.get("source", "Unknown")
        discovered = article.get("discovered_at", "")

        # 格式化时间
        if discovered:
            try:
                dt = datetime.fromisoformat(discovered.replace('+00:00', ''))
                time_str = dt.strftime("%m-%d %H:%M")
            except:
                time_str = discovered[:16]
        else:
            time_str = "N/A"

        print(f"\n{i}. {title[:70]}")
        print(f"   来源: {src} | 发现: {time_str}")
        print(f"   {url[:90]}")

    print(f"\n共 {len(articles)} 篇")

def show_stats():
    """显示统计信息"""
    state = load_state()

    # 按状态统计
    status_count = {}
    for article in state["seen_articles"]:
        status = article.get("status", "unread")
        status_count[status] = status_count.get(status, 0) + 1

    # 按来源统计
    source_count = {}
    for article in state["seen_articles"]:
        source = article.get("source", "Unknown")
        source_count[source] = source_count.get(source, 0) + 1

    print("\n📊 素材库统计")
    print("="*60)

    print("\n**按状态**:")
    for status in ["starred", "to_write", "urgent", "read", "skipped", "unread"]:
        count = status_count.get(status, 0)
        if count > 0:
            emoji = EMOJI_MAP.get(status, "")
            print(f"  {emoji} {status:12s}: {count:3d}")

    print("\n**按来源**:")
    for source, count in sorted(source_count.items(), key=lambda x: x[1], reverse=True):
        print(f"  {source:20s}: {count:3d}")

    print(f"\n总计: {len(state['seen_articles'])} 篇")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="查询素材库文章")
    parser.add_argument("--status", choices=["read", "starred", "to_write", "skipped", "urgent", "unread"],
                        help="按状态筛选")
    parser.add_argument("--source", help="按来源筛选")
    parser.add_argument("--limit", type=int, help="限制数量")
    parser.add_argument("--stats", action="store_true", help="显示统计信息")

    args = parser.parse_args()

    if args.stats:
        show_stats()
    else:
        list_by_status(args.status, args.source, args.limit)
