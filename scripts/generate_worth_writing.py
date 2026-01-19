#!/usr/bin/env python3
"""
生成"值得写.md"文件

功能：
- 从state.json读取标记为"to_write"的文章
- 按主题聚类
- 输出值得创作的选题

设计哲学：
- 数据来源是state.json（单一真相源）
- 聚类和推荐逻辑由Claude完成
- 脚本只负责数据提取和格式化
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timezone

# 添加shared目录到路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "shared"))

from path_utils import get_state_file_path, get_output_dir

# ========================================
# 数据提取
# ========================================

def load_state():
    """加载state.json"""
    state_file = get_state_file_path()
    with open(state_file, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_worth_writing(state):
    """
    提取标记为"to_write"的文章

    返回：按来源分组的文章列表
    """
    worth_writing = []

    for article in state.get("seen_articles", []):
        if article.get("status") == "to_write":
            worth_writing.append(article)

    # 按来源分组
    by_source = {}
    for article in worth_writing:
        source = article.get("source", "未知来源")
        if source not in by_source:
            by_source[source] = []
        by_source[source].append(article)

    return by_source, len(worth_writing)


# ========================================
# 文件生成
# ========================================

def generate_worth_writing_file(by_source, total_count):
    """
    生成"值得写.md"文件

    格式：
    - 按来源分组
    - 每个文章显示标题、链接、发现时间
    - 尾部添加提示：请Claude分析并给出写作建议
    """
    output_dir = get_output_dir()
    output_file = output_dir / "值得写.md"

    now = datetime.now(timezone.utc)
    timestamp = now.strftime("%Y-%m-%d %H:%M UTC")

    lines = []
    lines.append("# 值得写的选题 ✍️\n\n")
    lines.append(f"> 📝 标记为\"值得写\"的文章汇总\n")
    lines.append(f"> 📊 共 {total_count} 篇文章\n")
    lines.append(f"> 🔄 最后更新：{timestamp}\n\n")
    lines.append("---\n\n")

    if total_count == 0:
        lines.append("暂无标记为\"值得写\"的文章。\n\n")
        lines.append("**提示**：在周刊索引中用 📒 emoji标记值得创作的文章，它们会自动出现在这里。\n")
    else:
        # 按来源输出
        for source in sorted(by_source.keys()):
            articles = by_source[source]
            lines.append(f"## {source}\n\n")

            for article in articles:
                title = article.get("title", "无标题")
                url = article.get("url", "")
                discovered = article.get("discovered_at", "")

                lines.append(f"### {title}\n")
                lines.append(f"- **链接**: {url}\n")
                lines.append(f"- **发现时间**: {discovered}\n")
                lines.append("\n")

        lines.append("---\n\n")
        lines.append("## 💡 下一步\n\n")
        lines.append("请Claude分析以上内容，给出：\n")
        lines.append("1. 主题聚类（哪些文章可以合并成一个选题）\n")
        lines.append("2. 每个选题的切入角度建议\n")
        lines.append("3. 推荐的写作优先级\n")

    # 写入文件
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("".join(lines))

    return output_file


# ========================================
# 主函数
# ========================================

def main():
    """主函数"""
    print("📝 生成\"值得写.md\"文件...")

    # 加载数据
    state = load_state()

    # 提取值得写的文章
    by_source, total_count = extract_worth_writing(state)

    # 生成文件
    output_file = generate_worth_writing_file(by_source, total_count)

    print(f"✅ 已生成：{output_file}")
    print(f"📊 共 {total_count} 篇值得写的文章")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ 执行失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
