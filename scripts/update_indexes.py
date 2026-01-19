#!/usr/bin/env python3
"""
更新所有索引

在打标emoji后运行此脚本，一键更新：
- ⭐️收藏精选.md
- 值得写.md
- （可选）每周Inbox索引
"""

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent

def main():
    """主函数：依次更新所有索引"""
    print("🔄 更新所有索引...\n")

    # 1. 同步emoji标记
    print("📋 同步emoji标记...")
    try:
        from sync_status import sync_status_to_state
        sync_status_to_state()
    except Exception as e:
        print(f"  ❌ 同步失败: {e}")
        return 1

    # 2. 更新收藏精选
    print("\n⭐️ 更新收藏精选...")
    try:
        from generate_starred_index import generate_starred_index
        generate_starred_index()
    except Exception as e:
        print(f"  ❌ 生成失败: {e}")
        return 1

    # 3. 更新值得写索引
    print("\n✍️  更新值得写索引...")
    try:
        from generate_worth_writing import main as generate_worth_writing
        generate_worth_writing()
    except Exception as e:
        print(f"  ❌ 生成失败: {e}")
        return 1

    print("\n✅ 所有索引已更新")
    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ 执行失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
