#!/usr/bin/env python3
"""
生成每周素材索引（带emoji状态标记）
"""

import json
import re
import sys
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict

SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "shared"))

from path_utils import get_state_file_path, get_weekly_index_path

STATE_FILE = get_state_file_path()

# 状态到emoji的映射
EMOJI_MAP = {
    "read": "✅",
    "starred": "⭐️",
    "to_write": "📒",
    "skipped": "❌",
    "urgent": "🔥"
}

def load_state():
    """加载state.json"""
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def get_week_number(date_str):
    """获取ISO周数"""
    dt = datetime.fromisoformat(date_str.replace('+00:00', ''))
    return dt.isocalendar()[1]

def get_article_emoji(article):
    """根据文章状态返回emoji"""
    status = article.get("status", "unread")
    if status in EMOJI_MAP:
        return f" {EMOJI_MAP[status]}"
    return ""

def generate_index_for_week(week_num, year=2025):
    """生成指定周的索引（Inbox模式：只显示未处理的文章）"""
    state = load_state()

    # 筛选本周的文章
    week_articles = []
    for article in state["seen_articles"]:
        discovered = article.get("discovered_at", "")
        if not discovered:
            continue

        article_week = get_week_number(discovered)
        if article_week == week_num:
            # Inbox模式：过滤已处理的文章
            status = article.get("status", "unread")
            # 跳过已读、已跳过、已收藏的文章
            if status in ["read", "skipped", "starred"]:
                continue
            week_articles.append(article)

    if not week_articles:
        print(f"  ⚠️  第{week_num}周没有文章")
        return

    # 按来源分组
    by_source = defaultdict(list)
    for article in week_articles:
        source = article.get("source", "Unknown")
        by_source[source].append(article)

    # 生成markdown
    content = []
    content.append(f"# {year}年第{week_num}周素材汇总 📥\n")
    content.append("> 💡 **Inbox模式**：本索引只显示未处理的文章")
    content.append("> - ✅已读、❌跳过、⭐️收藏的文章已自动移除")
    content.append("> - 📒待写作的文章仍在此处")
    content.append("> - 周末目标：清空此索引 = 全部处理完\n")
    content.append(f"> 📅 采集周次: 第 {week_num} 周")
    content.append(f"> 📊 待处理: {len(week_articles)} 篇")
    content.append(f"> 🔗 来源: {', '.join(sorted(by_source.keys()))}")
    content.append(f"> 🔄 最后更新: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n")
    content.append("---\n")

    # 来源优先级
    source_priority = {
        "Ben's Bites": 1,
        "TLDR AI": 2,
        "Import AI": 3,
        "Hugging Face Papers": 4,
        "Hacker News": 5,
        "Product Hunt": 6,
        "Wait But Why": 7,
        "James Clear 3-2-1": 8
    }

    # 按优先级排序
    sorted_sources = sorted(by_source.keys(), key=lambda x: source_priority.get(x, 99))

    for source in sorted_sources:
        articles = by_source[source]

        # 按发现时间降序排序（新文章在前）
        articles_sorted = sorted(
            articles,
            key=lambda x: x.get("discovered_at", ""),
            reverse=True
        )

        content.append(f"\n## 📰 {source}\n")

        for article in articles_sorted:
            emoji = get_article_emoji(article)
            title = article.get("title", "Untitled")
            url = article.get("url", "")
            summary = article.get("summary", "")

            content.append(f"### {title}{emoji}")
            content.append(f"- **URL**: {url}")
            if summary:
                content.append(f"- **摘要**: {summary}")
            content.append("")

    content.append("\n---\n")
    content.append(f"\n**生成时间**: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    content.append(f"**素材来源**: daily-topic-selector skill")

    # 写入文件
    index_file = get_weekly_index_path(year, week_num)
    index_file.parent.mkdir(parents=True, exist_ok=True)

    with open(index_file, "w", encoding="utf-8") as f:
        f.write("\n".join(content))

    print(f"✅ 生成索引: {index_file}")
    print(f"   共 {len(week_articles)} 篇文章，来自 {len(by_source)} 个源")

    # 统计emoji
    status_count = defaultdict(int)
    for article in week_articles:
        status = article.get("status", "unread")
        status_count[status] += 1

    if any(s != "unread" for s in status_count.keys()):
        print(f"\n   📊 状态分布:")
        for status, count in status_count.items():
            if status != "unread":
                emoji = EMOJI_MAP.get(status, "")
                print(f"      {emoji} {status}: {count}")

def generate_current_week():
    """生成当前周的索引"""
    now = datetime.now(timezone.utc)
    week_num = now.isocalendar()[1]
    year = now.year

    print(f"🔍 生成第 {week_num} 周索引...")
    generate_index_for_week(week_num, year)

if __name__ == "__main__":
    try:
        generate_current_week()
    except Exception as e:
        print(f"\n❌ 生成失败: {e}")
        import traceback
        traceback.print_exc()
