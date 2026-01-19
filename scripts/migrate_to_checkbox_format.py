#!/usr/bin/env python3
"""
将旧格式的周刊文件迁移到新的Checkbox格式

旧格式：
- **标题**: Title
- **链接**: URL

新格式：
- [ ] **标题**: Title
      **链接**: URL

运行一次即可，会自动备份原文件
"""

import sys
import re
from pathlib import Path
from datetime import datetime

# 添加共享模块路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "shared"))

from path_utils import get_output_dir


def migrate_file(file_path):
    """
    转换单个文件格式
    """
    print(f"📝 转换 {file_path.name}...")

    # 备份原文件
    backup_path = file_path.with_suffix('.md.backup')
    if not backup_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            backup_content = f.read()
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(backup_content)
        print(f"  💾 已备份到 {backup_path.name}")

    # 读取文件
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # 转换逻辑
    new_lines = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # 检测旧格式的条目（- **标题**:）
        if re.match(r'^- \*\*标题\*\*:', line):
            # 转换为checkbox格式
            new_lines.append(line.replace('- **标题**:', '- [ ] **标题**:'))

            # 后续行添加缩进
            i += 1
            while i < len(lines):
                next_line = lines[i]

                # 如果是空行，保持
                if next_line.strip() == '':
                    new_lines.append(next_line)
                    i += 1
                    break

                # 如果是下一个条目或标题，停止
                if next_line.startswith('### ') or next_line.startswith('- **标题**:') or next_line.startswith('## '):
                    break

                # 如果已经是缩进格式（新格式混入旧格式），保持
                if next_line.startswith('      '):
                    new_lines.append(next_line)
                # 否则添加缩进
                elif next_line.startswith('- **'):
                    new_lines.append('      ' + next_line[2:])
                else:
                    new_lines.append(next_line)

                i += 1
        else:
            # 其他行保持原样
            new_lines.append(line)
            i += 1

    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)

    print(f"  ✅ 转换完成")


def migrate_all():
    """
    转换所有周刊文件
    """
    output_dir = get_output_dir()

    # 查找所有周刊文件
    weekly_files = sorted(output_dir.glob("*-第*周.md"))

    if not weekly_files:
        print("📭 没有找到周刊文件")
        return

    print(f"🔄 准备转换 {len(weekly_files)} 个文件...\n")

    for weekly_file in weekly_files:
        migrate_file(weekly_file)
        print()

    print("=" * 50)
    print("✨ 迁移完成！")
    print("\n📌 提示:")
    print("  1. 原文件已备份为 .md.backup")
    print("  2. 现在可以在Obsidian中点击checkbox标记")
    print("  3. 运行 process_marked_items.py 自动处理")


if __name__ == "__main__":
    try:
        migrate_all()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 迁移失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
