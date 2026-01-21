#!/usr/bin/env python3
"""
每日选题素材采集器
从配置的多个来源抓取最新内容
"""

import json
import sys
import os
from datetime import datetime, timezone
from pathlib import Path
import hashlib

# 添加parsers目录到路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "parsers"))
sys.path.insert(0, str(SCRIPT_DIR / "shared"))

from web_utils import NetworkError
from jamesclear import parse_jamesclear
from bensbites import parse_bensbites
from waitbutwhy import parse_waitbutwhy
from hackernews import parse_hackernews
from producthunt import parse_producthunt
from importai import parse_importai
from huggingface import parse_huggingface
from tldrai import parse_tldrai
from yuanchaofa import parse_yuanchaofa
from brainfood import parse_brainfood
from austinkleon import parse_austinkleon
from paulgraham import parse_paulgraham
from lexfridman import parse_lexfridman
from cognitiverevolution import parse_cognitiverevolution
from hours80k import parse_hours80k
from latentspace import parse_latentspace
from hackernoon import parse_hackernoon as parse_hackernoon_channel
from kdnuggets import parse_kdnuggets
from scotthyoung import parse_scotthyoung
from readwise import parse_readwise
from substack_generic import (
    parse_dcthemedian, parse_markmcneilly, parse_businessanalytics,
    parse_aileadershipedge, parse_chinai, parse_substack_rss as parse_whytryai,
    parse_memia, parse_ai2roi, parse_natesnewsletter, parse_aichangeseverything
)
from beehiiv_generic import parse_therundown, parse_theneuron
from oneusefulthing import parse_oneusefulthing
from path_utils import get_content_log_path, get_state_file_path, get_weekly_index_path

# 解析器映射
PARSERS = {
    "jamesclear": parse_jamesclear,
    "bensbites": parse_bensbites,
    "waitbutwhy": parse_waitbutwhy,
    "hackernews": parse_hackernews,
    "producthunt": parse_producthunt,
    "importai": parse_importai,
    "huggingface": parse_huggingface,
    "tldrai": parse_tldrai,
    "yuanchaofa": parse_yuanchaofa,
    "brainfood": parse_brainfood,
    "austinkleon": parse_austinkleon,
    "paulgraham": parse_paulgraham,
    "lexfridman": parse_lexfridman,
    "cognitiverevolution": parse_cognitiverevolution,
    "hours80k": parse_hours80k,
    "latentspace": parse_latentspace,
    "hackernoon": parse_hackernoon_channel,
    "kdnuggets": parse_kdnuggets,
    "scotthyoung": parse_scotthyoung,
    "readwise": parse_readwise,
    "dcthemedian": parse_dcthemedian,
    "markmcneilly": parse_markmcneilly,
    "businessanalytics": parse_businessanalytics,
    "whytryai": parse_whytryai,
    "therundown": parse_therundown,
    "theneuron": parse_theneuron,
    "aileadershipedge": parse_aileadershipedge,
    "chinai": parse_chinai,
    "oneusefulthing": parse_oneusefulthing,
    "memia": parse_memia,
    "ai2roi": parse_ai2roi,
    "natesnewsletter": parse_natesnewsletter,
    "aichangeseverything": parse_aichangeseverything,
}

def url_hash(url: str) -> str:
    """生成URL的短hash用于快速查重"""
    return hashlib.md5(url.encode()).hexdigest()[:12]

def load_state():
    """加载状态文件"""
    state_file = get_state_file_path()
    with open(state_file, "r", encoding="utf-8") as f:
        return json.load(f)

def save_state(state):
    """保存状态文件"""
    state_file = get_state_file_path()
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def load_sources():
    """加载来源配置"""
    sources_file = SCRIPT_DIR.parent / "config" / "sources.json"
    with open(sources_file, "r", encoding="utf-8") as f:
        return json.load(f)["sources"]

def save_sources(sources):
    """保存来源配置（更新last_checked）"""
    sources_file = SCRIPT_DIR.parent / "config" / "sources.json"
    with open(sources_file, "w", encoding="utf-8") as f:
        json.dump({"sources": sources}, f, indent=2, ensure_ascii=False)

def append_to_weekly_log(articles, date_str):
    """
    将新文章追加到本周的周刊文件

    设计哲学：
    - 采集脚本只负责记录原始数据
    - 翻译由Claude在读取文件后批量完成
    - 简单 > 复杂，无需API调用
    """
    from path_utils import get_weekly_index_path

    # 获取当前周数
    now = datetime.now(timezone.utc)
    year = now.year
    week_num = now.isocalendar()[1]

    # 获取本周文件路径
    weekly_file = get_weekly_index_path(year, week_num)

    # 确保文件存在
    if not weekly_file.exists():
        weekly_file.parent.mkdir(parents=True, exist_ok=True)
        with open(weekly_file, "w", encoding="utf-8") as f:
            f.write(f"# {year}-第{week_num}周 素材采集\n\n")
            f.write(f"> 📅 周期：{year}年第{week_num}周\n")
            f.write(f"> 🔄 最后更新：\n\n")
            f.write("---\n\n")

    # 读取现有内容
    with open(weekly_file, "r", encoding="utf-8") as f:
        content = f.read()

    # 构建新内容
    new_entries = []
    new_entries.append(f"## {date_str}\n\n")

    for article in articles:
        new_entries.append(f"### {article['source']}\n")
        # Checkbox格式：Obsidian友好，默认未勾选
        new_entries.append(f"- [ ] **标题**: {article['title']}\n")
        new_entries.append(f"      **链接**: {article['url']}\n")
        new_entries.append(f"      **时间**: {article['discovered_at']}\n")

        if article.get('summary'):
            new_entries.append(f"      **摘要**: {article['summary']}\n")

        new_entries.append("\n")

    # 在分隔线后插入新内容
    if "---" in content:
        parts = content.split("---", 1)
        new_content = parts[0] + "---\n\n" + "".join(new_entries) + parts[1]
    else:
        new_content = content + "\n" + "".join(new_entries)

    # 更新时间戳
    now_str = now.strftime("%Y-%m-%d %H:%M:%S UTC")
    new_content = new_content.replace("> 🔄 最后更新：\n", f"> 🔄 最后更新：{now_str}\n")

    # 写回文件
    with open(weekly_file, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"  ✅ 已保存到 {weekly_file.name}", file=sys.stderr)

def append_to_content_log(articles, date_str):
    """
    将新文章追加到完整历史记录（content_log.md）

    设计哲学：
    - 完整历史档案，只增不减
    - 所有抓取的文章都记录，永不删除
    - 按时间排序，便于回溯和搜索
    - 作为"档案馆"，而周刊是"工作台"
    """
    from path_utils import get_content_log_path

    content_log = get_content_log_path()

    # 确保文件存在
    if not content_log.exists():
        content_log.parent.mkdir(parents=True, exist_ok=True)
        with open(content_log, "w", encoding="utf-8") as f:
            f.write("# 每日内容采集日志\n\n")
            f.write(f"> 📚 完整历史档案 - 所有抓取的文章，按时间排序\n")
            f.write(f"> ⚠️  此文件只增不减，不会删除任何记录\n")
            f.write(f"> 🔄 最后更新：\n\n")

    # 读取现有内容
    with open(content_log, "r", encoding="utf-8") as f:
        content = f.read()

    # 构建新内容
    new_entries = []
    new_entries.append(f"## {date_str}\n\n")

    for article in articles:
        new_entries.append(f"### {article['source']}\n")
        new_entries.append(f"- **标题**: {article['title']}\n")
        new_entries.append(f"- **链接**: {article['url']}\n")
        new_entries.append(f"- **发现时间**: {article['discovered_at']}\n")

        if article.get('summary'):
            new_entries.append(f"- **摘要**: {article['summary']}\n")

        new_entries.append("\n")

    # 在头部后插入新内容（最新的在上面）
    # 找到第一个 ## 标题的位置
    lines = content.split('\n')
    header_end = 0
    for i, line in enumerate(lines):
        if line.startswith('## '):
            header_end = i
            break

    if header_end > 0:
        # 在头部和第一个日期之间插入
        header = '\n'.join(lines[:header_end])
        rest = '\n'.join(lines[header_end:])

        # 更新时间戳
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        header = header.replace("> 🔄 最后更新：", f"> 🔄 最后更新：{now_str}")
        if "> 🔄 最后更新：\n" in header:
            header = header.replace("> 🔄 最后更新：\n", f"> 🔄 最后更新：{now_str}\n")

        new_content = header + "\n\n" + "".join(new_entries) + rest
    else:
        # 文件可能是新的或格式不对，直接追加
        new_content = content + "\n\n" + "".join(new_entries)

    # 写回文件
    with open(content_log, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"  ✅ 已追加到完整历史：{content_log.name}", file=sys.stderr)

def fetch_all():
    """主函数：抓取所有来源"""
    print("🔍 开始检查更新...")

    # 先同步emoji标记状态
    try:
        from sync_status import sync_status_to_state
        print("\n📋 同步emoji标记...")
        sync_status_to_state()
    except Exception as e:
        print(f"  ⚠️  同步状态失败（跳过）: {e}")

    # 加载配置和状态
    sources = load_sources()
    state = load_state()

    # 构建已见过的URL集合（用hash加速查找）
    seen_urls = {article["hash"]: article["url"] for article in state["seen_articles"]}

    # 收集新文章
    all_new_articles = []
    
    # 统计信息
    stats = {
        "total": 0,
        "success": 0,
        "skipped": 0,
        "failed": 0
    }
    skip_details = []

    # 遍历所有启用的来源
    for source in sources:
        if not source["enabled"]:
            continue
            
        stats["total"] += 1

        source_id = source["id"]
        parser_name = source["parser"]

        print(f"\n📡 检查 {source['name']}...")

        # 获取解析器
        if parser_name not in PARSERS:
            print(f"  ❌ 未找到解析器: {parser_name}")
            stats["failed"] += 1
            continue

        parser = PARSERS[parser_name]

        try:
            # 调用解析器
            articles = parser(source)

            # 过滤已见过的文章
            new_articles = []
            for article in articles:
                url = article["url"]
                hash_val = url_hash(url)

                if hash_val not in seen_urls:
                    # 新文章！
                    article["hash"] = hash_val
                    article["source"] = source["name"]
                    article["discovered_at"] = datetime.now(timezone.utc).strftime("%H:%M")

                    new_articles.append(article)
                    all_new_articles.append(article)

                    # 加入已见集合
                    seen_urls[hash_val] = url
                    state["seen_articles"].append({
                        "source": source["name"],
                        "url": url,
                        "title": article["title"],
                        "discovered_at": datetime.now(timezone.utc).isoformat(),
                        "hash": hash_val,
                        "status": "unread",  # 新文章默认未读
                        "tags": []
                    })

            print(f"  ✅ 发现 {len(new_articles)} 篇新文章")
            
            # 更新来源的last_checked
            source["last_checked"] = datetime.now(timezone.utc).isoformat()
            stats["success"] += 1

        except NetworkError as e:
            print(f"  ⚠️  跳过 (网络错误): {e}")
            stats["skipped"] += 1
            skip_details.append(f"{source['name']}: {e}")

        except Exception as e:
            print(f"  ❌ 抓取失败: {e}")
            import traceback
            traceback.print_exc()
            stats["failed"] += 1

    # 保存状态
    state["last_global_check"] = datetime.now(timezone.utc).isoformat()
    save_state(state)
    save_sources(sources)
    
    # 输出测试报告
    print("\n" + "="*50)
    print("📊 测试执行报告")
    print("="*50)
    print(f"总测试用例数: {stats['total']}")
    print(f"✅ 成功执行数: {stats['success']}")
    print(f"⏭️  跳过数: {stats['skipped']}")
    for detail in skip_details:
        print(f"   - {detail}")
    print(f"❌ 失败数: {stats['failed']}")
    print("="*50)

    # 追加到周刊和完整历史
    if all_new_articles:
        today = datetime.now().strftime("%Y-%m-%d")
        append_to_weekly_log(all_new_articles, today)  # 工作队列
        append_to_content_log(all_new_articles, today)  # 完整历史

        # 获取周刊文件路径
        week_num = datetime.now().isocalendar()[1]
        year = datetime.now().year
        weekly_file = get_weekly_index_path(year, week_num)

        print(f"\n✨ 总计发现 {len(all_new_articles)} 篇新文章")
        print(f"   📋 已写入周刊（工作队列）")
        print(f"   📚 已追加到完整历史（永久档案）")

        # ============================================================
        # 🚨 强制翻译指令 - Claude必须立即执行
        # ============================================================
        print(f"\n" + "=" * 60)
        print(f"🚨 CLAUDE_ACTION_REQUIRED: TRANSLATE_TITLES")
        print(f"=" * 60)
        print(f"")
        print(f"📄 待翻译文件: {weekly_file}")
        print(f"📊 新增条目数: {len(all_new_articles)}")
        print(f"")
        print(f"执行步骤:")
        print(f"  1. 读取上述周刊文件")
        print(f"  2. 找到所有纯英文标题（格式: **标题**: English Title）")
        print(f"  3. 翻译为中文，格式: **标题**: English Title / 中文翻译")
        print(f"  4. 用Edit工具写回文件")
        print(f"")
        print(f"翻译规范:")
        print(f"  - 技术术语保留原文: Transformer, AGI, LLM, API, SDK")
        print(f"  - 专有名词保留原文: Claude, OpenAI, GPT")
        print(f"  - 用简洁中文，不用书面语")
        print(f"=" * 60)
    else:
        print(f"\n💤 没有发现新文章")

    return len(all_new_articles)

if __name__ == "__main__":
    try:
        count = fetch_all()
        sys.exit(0 if count >= 0 else 1)
    except Exception as e:
        print(f"\n❌ 执行失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
