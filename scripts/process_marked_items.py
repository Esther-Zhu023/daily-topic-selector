#!/usr/bin/env python3
"""
处理已标记的素材条目

工作流:
1. 扫描所有周刊文件（2026-第N周.md）
2. 识别标记状态：
   - [x] 无emoji → 归档到 archived/YYYY-WNN.md
   - [x] ⭐️ → 转移到 ⭐️收藏精选.md
   - [ ] → 保持原位（待处理）
3. 更新原文件，移除已处理条目

设计哲学：
- 简化操作：只需checkbox + ⭐️两个维度
- 自动化归档：减少手动整理负担
- 保持追溯：归档文件按周组织，可随时查看
"""

import re
import sys
from pathlib import Path
from datetime import datetime, timezone

# 添加共享模块路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "shared"))

from path_utils import get_output_dir, get_starred_index_path, get_state_file_path
import json


# ============================================================
# 状态同步
# ============================================================

def load_state():
    state_path = get_state_file_path()
    if state_path.exists():
        with open(state_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"seen_articles": []}

def save_state(state):
    state_path = get_state_file_path()
    with open(state_path, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def update_article_status(state, url, new_status):
    """更新state中对应文章的状态"""
    if not url:
        return False
        
    updated = False
    for article in state.get("seen_articles", []):
        if article.get("url") == url:
            article["status"] = new_status
            article["status_updated_at"] = datetime.now(timezone.utc).isoformat()
            updated = True
            # 注意：不要break，可能有重复URL（虽然理论上不应该）
            
    return updated


# ============================================================
# 解析器
# ============================================================

class ArticleEntry:
    """文章条目数据结构"""
    def __init__(self):
        self.checked = False  # checkbox是否勾选
        self.starred = False  # 是否标记⭐️
        self.source = ""      # 来源
        self.title = ""       # 标题
        self.url = ""         # 链接
        self.time = ""        # 时间
        self.summary = ""     # 摘要
        self.raw_lines = []   # 原始行（用于归档）


def parse_weekly_file(file_path):
    """
    解析周刊文件，提取所有条目

    返回:
        - to_archive: 需要归档的条目（已读-不感兴趣）
        - to_star: 需要收藏的条目（已读-收藏）
        - to_keep: 保持的行（未处理条目 + 其他内容）
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    to_archive = []
    to_star = []
    to_keep = []
    to_write = []  # 新增：待写条目列表，用于更新状态

    i = 0
    current_source = None

    while i < len(lines):
        line = lines[i]
        
        # 检测来源标题（### Source）
        if line.startswith('### '):
            current_source = line.strip().replace('### ', '')
            to_keep.append(line)
            i += 1
            continue

        # 检测条目（支持 [x] 已读，[s] 或 [*] 收藏）
        # [x] = 归档
        # [s] / [*] = 收藏
        # [!] / [w] = 待写 (保留)
        checkbox_match = re.match(r'^- \[([ xXsS*!wW])\] (.+)', line)

        if checkbox_match:
            mark_char = checkbox_match.group(1)
            # 只要不是空格，都算已处理
            checked = mark_char != ' '
            rest_of_line = checkbox_match.group(2)

            # 检查收藏标记
            # 1. Checkbox 内是 s, S, *
            # 2. 或者标题行包含 ⭐, #star 等
            # 注意：Obsidian 可能会自动把 [*] 渲染成其他样子，或者用户可能输入了中文全角符号？
            # 我们增加一些兼容性检查
            is_special_mark = mark_char in ['s', 'S', '*', '＊']
            
            starred_markers = ['⭐', '⭐️', '#star', '#fav', '#收藏']
            has_star_text = any(m in rest_of_line for m in starred_markers)
            
            starred = is_special_mark or has_star_text
            
            # 检查待写标记 (To Write)
            # 1. Checkbox 内是 !, w, W
            # 2. 或者标题行包含 📒
            is_write_mark = mark_char in ['!', 'w', 'W']
            write_markers = ['📒', '#write', '#todo']
            has_write_text = any(m in rest_of_line for m in write_markers)
            
            to_write_flag = is_write_mark or has_write_text

            # 提取标题
            title_match = re.search(r'\*\*标题\*\*:\s*(.+)', rest_of_line)
            title = title_match.group(1).strip() if title_match else ""

            # 收集完整条目（包括后续的链接、时间、摘要行）
            entry = ArticleEntry()
            entry.checked = checked
            entry.starred = starred
            entry.source = current_source or "未分类"
            entry.title = title
            entry.raw_lines.append(line)

            # 读取后续缩进行（链接、时间、摘要）
            i += 1
            while i < len(lines) and (lines[i].startswith('      ') or lines[i].strip() == ''):
                entry.raw_lines.append(lines[i])

                # 提取URL
                url_match = re.search(r'\*\*链接\*\*:\s*(.+)', lines[i])
                if url_match:
                    entry.url = url_match.group(1).strip()

                # 提取时间
                time_match = re.search(r'\*\*时间\*\*:\s*(.+)', lines[i])
                if time_match:
                    entry.time = time_match.group(1).strip()

                # 提取摘要
                summary_match = re.search(r'\*\*摘要\*\*:\s*(.+)', lines[i])
                if summary_match:
                    entry.summary = summary_match.group(1).strip()

                i += 1

            # 分类处理
            if to_write_flag: # 重命名变量避免冲突
                # 待写 → 保持原位 (不归档，不收藏)
                # 但需要记录下来更新状态
                to_keep.extend(entry.raw_lines)
                to_write.append(entry)
                
            elif checked and starred:
                # 已读 + 收藏 → 转移到收藏库
                to_star.append(entry)
            elif checked and not starred:
                # 已读 + 不感兴趣 → 归档
                to_archive.append(entry)
            else:
                # 未读 → 保持原位
                to_keep.extend(entry.raw_lines)
        else:
            # 其他行（标题、分隔符等）保持原样
            to_keep.append(line)
            i += 1

    return to_archive, to_star, to_keep, to_write


# ============================================================
# 归档处理
# ============================================================

def archive_entries(entries, year, week):
    """
    将条目归档到 archived/YYYY-WNN.md
    """
    if not entries:
        return

    output_dir = get_output_dir()
    archived_dir = output_dir / "archived"
    archived_dir.mkdir(exist_ok=True)

    # 归档文件名：2026-W02.md
    archive_file = archived_dir / f"{year}-W{week:02d}.md"

    # 如果文件不存在，创建头部
    if not archive_file.exists():
        with open(archive_file, 'w', encoding='utf-8') as f:
            f.write(f"# {year}-第{week}周 已归档素材\n\n")
            f.write(f"> 📦 已读但不感兴趣的素材\n")
            f.write(f"> 🔄 归档时间: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n\n")
            f.write("---\n\n")

    # 追加条目
    with open(archive_file, 'a', encoding='utf-8') as f:
        for entry in entries:
            f.write(f"### {entry.source}\n")
            f.writelines(entry.raw_lines)
            f.write("\n")

    print(f"  📦 归档 {len(entries)} 条到 {archive_file.name}")


# ============================================================
# 收藏处理
# ============================================================

def add_to_starred(entries):
    """
    将条目添加到 ⭐️收藏精选.md
    """
    if not entries:
        return

    starred_file = get_starred_index_path()

    # 读取现有内容
    if starred_file.exists():
        with open(starred_file, 'r', encoding='utf-8') as f:
            content = f.read()
    else:
        # 创建新文件
        content = "# ⭐️ 收藏精选\n\n"
        content += "> 📚 不限时间的永久收藏\n"
        content += "> 🎯 值得深读、反复品味的文章\n"
        content += f"> 🔄 最后更新: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n\n"
        content += "---\n\n"
        content += "## 🤖 AI技术前沿\n\n"

    # 找到"🤖 AI技术前沿"分类位置
    if "## 🤖 AI技术前沿" in content:
        # 在该分类下追加
        parts = content.split("## 🤖 AI技术前沿", 1)

        # 构建新条目
        new_entries = []
        starred_markers = ['⭐', '⭐️', '#star', '#fav', '#收藏']
        
        for entry in entries:
            # 移除标题中的⭐️标记和文本标签
            clean_title = entry.title
            for marker in starred_markers:
                clean_title = clean_title.replace(marker, '')
            clean_title = clean_title.strip()

            new_entries.append(f"### {clean_title}\n")
            new_entries.append(f"- **URL**: {entry.url}\n")
            new_entries.append(f"- **来源**: {entry.source}\n")
            new_entries.append(f"- **收藏时间**: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n")
            if entry.summary:
                new_entries.append(f"- **摘要**: {entry.summary}\n")
            new_entries.append("\n")

        # 插入到分类下方
        # 找到下一个 ## 标题的位置（如果有）
        rest = parts[1]
        next_section = re.search(r'\n## ', rest)

        if next_section:
            # 在下一个分类之前插入
            pos = next_section.start()
            new_content = parts[0] + "## 🤖 AI技术前沿\n\n" + "".join(new_entries) + rest[pos:]
        else:
            # 追加到文件末尾
            new_content = parts[0] + "## 🤖 AI技术前沿\n\n" + rest + "".join(new_entries)
    else:
        # 如果没有该分类，在末尾创建
        new_entries = ["## 🤖 AI技术前沿\n\n"]
        starred_markers = ['⭐', '⭐️', '#star', '#fav', '#收藏']
        
        for entry in entries:
            clean_title = entry.title
            for marker in starred_markers:
                clean_title = clean_title.replace(marker, '')
            clean_title = clean_title.strip()
            
            new_entries.append(f"### {clean_title}\n")
            new_entries.append(f"- **URL**: {entry.url}\n")
            new_entries.append(f"- **来源**: {entry.source}\n")
            new_entries.append(f"- **收藏时间**: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n")
            if entry.summary:
                new_entries.append(f"- **摘要**: {entry.summary}\n")
            new_entries.append("\n")

        new_content = content + "\n" + "".join(new_entries)

    # 更新时间戳
    new_content = re.sub(
        r'> 🔄 最后更新:.*',
        f"> 🔄 最后更新: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        new_content
    )

    # 写回文件
    with open(starred_file, 'w', encoding='utf-8') as f:
        f.write(new_content)

    print(f"  ⭐ 收藏 {len(entries)} 条到 {starred_file.name}")


# ============================================================
# 主处理流程
# ============================================================

def process_all_weekly_files():
    """
    处理所有周刊文件
    """
    output_dir = get_output_dir()

    # 查找所有周刊文件（匹配 YYYY-第N周.md），排除 ._ 开头的临时文件
    weekly_files = sorted([f for f in output_dir.glob("*-第*周.md") if not f.name.startswith("._")])

    if not weekly_files:
        print("📭 没有找到周刊文件")
        return

    print(f"🔍 扫描 {len(weekly_files)} 个周刊文件...\n")
    
    # 加载状态
    state = load_state()
    state_modified = False

    total_archived = 0
    total_starred = 0

    for weekly_file in weekly_files:
        # 提取年份和周数
        match = re.search(r'(\d{4})-第(\d+)周', weekly_file.name)
        if not match:
            continue

        year = int(match.group(1))
        week = int(match.group(2))

        print(f"📄 处理 {weekly_file.name}...")

        # 解析文件
        to_archive, to_star, to_keep, to_write = parse_weekly_file(weekly_file)
        
        # 更新待写状态
        if to_write:
            for entry in to_write:
                if update_article_status(state, entry.url, "to_write"):
                    state_modified = True
            print(f"  📒 标记 {len(to_write)} 条为待写")

        # 归档已读-不感兴趣的条目
        if to_archive:
            archive_entries(to_archive, year, week)
            total_archived += len(to_archive)
            
            # 更新状态
            for entry in to_archive:
                if update_article_status(state, entry.url, "read"):
                    state_modified = True

        # 转移收藏条目
        if to_star:
            add_to_starred(to_star)
            total_starred += len(to_star)
            
            # 更新状态
            for entry in to_star:
                if update_article_status(state, entry.url, "starred"):
                    state_modified = True

        # 更新原文件（移除已处理条目）
        if to_archive or to_star:
            with open(weekly_file, 'w', encoding='utf-8') as f:
                f.writelines(to_keep)
            print(f"  ✅ 已更新原文件")
        else:
            print(f"  💤 无需处理")

        print()
        
    # 保存状态更新
    if state_modified:
        save_state(state)
        print(f"💾 已同步状态到 state.json")

    print("=" * 50)
    print(f"✨ 处理完成！")
    print(f"  📦 归档: {total_archived} 条")
    print(f"  ⭐ 收藏: {total_starred} 条")


# ============================================================
# 入口
# ============================================================

if __name__ == "__main__":
    try:
        process_all_weekly_files()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 处理失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
