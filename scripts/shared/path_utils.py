#!/usr/bin/env python3
"""
路径配置工具
从 config/paths.json 加载输出路径配置
"""

import json
from pathlib import Path

# ====================================================================
# 路径解析
# ====================================================================

def get_skill_root():
    """获取 skill 根目录（从任意脚本位置）"""
    # 假设调用者在 scripts/ 或 scripts/parsers/ 下
    current = Path(__file__).parent  # scripts/shared/
    return current.parent.parent  # 返回 skill 根目录


def load_path_config():
    """
    加载路径配置文件
    返回配置字典,如果文件不存在则返回默认配置
    """
    skill_root = get_skill_root()
    config_file = skill_root / "config" / "paths.json"

    if not config_file.exists():
        # 回退到默认路径（向后兼容）
        print(f"⚠️  未找到 paths.json，使用默认路径")
        return get_default_paths()

    with open(config_file, "r", encoding="utf-8") as f:
        return json.load(f)


def get_default_paths():
    """
    默认路径配置（向后兼容）
    """
    skill_root = get_skill_root()
    return {
        "output_base_dir": str(skill_root / "data"),
        "files": {
            "content_log": "content_log.md",
            "recommendations": "recommendations.md"
        },
        "index_files": {
            "weekly_template": "{year}-第{week}周.md",
            "starred": "⭐️收藏精选.md"
        }
    }


# ====================================================================
# 路径获取接口
# ====================================================================

def get_output_dir():
    """
    获取输出基础目录
    返回: Path 对象（已展开 ~ 并确保目录存在）
    """
    config = load_path_config()
    base_dir = Path(config["output_base_dir"]).expanduser()

    # 确保目录存在
    base_dir.mkdir(parents=True, exist_ok=True)

    return base_dir


def get_content_log_path():
    """
    获取 content_log.md 的完整路径
    """
    config = load_path_config()
    base_dir = Path(config["output_base_dir"]).expanduser()
    filename = config["files"]["content_log"]

    return base_dir / filename


def get_recommendations_path():
    """
    获取 recommendations.md 的完整路径
    """
    config = load_path_config()
    base_dir = Path(config["output_base_dir"]).expanduser()
    filename = config["files"]["recommendations"]

    return base_dir / filename


def get_weekly_index_path(year, week):
    """
    获取周索引文件路径

    参数:
        year: 年份 (int)
        week: 周数 (int)
    返回:
        Path 对象
    """
    config = load_path_config()
    base_dir = Path(config["output_base_dir"]).expanduser()
    template = config["index_files"]["weekly_template"]

    filename = template.format(year=year, week=week)
    return base_dir / filename


def get_starred_index_path():
    """
    获取收藏索引文件路径
    """
    config = load_path_config()
    base_dir = Path(config["output_base_dir"]).expanduser()
    filename = config["index_files"]["starred"]

    return base_dir / filename


def get_state_file_path():
    """
    获取 state.json 路径（保持在技能目录）
    """
    skill_root = get_skill_root()
    return skill_root / "data" / "state.json"


# ====================================================================
# 调试信息
# ====================================================================

def print_path_info():
    """打印当前路径配置（用于调试）"""
    config = load_path_config()

    print("📂 路径配置:")
    print(f"  输出目录: {config['output_base_dir']}")
    print(f"  content_log: {get_content_log_path()}")
    print(f"  recommendations: {get_recommendations_path()}")
    print(f"  周索引示例: {get_weekly_index_path(2025, 1)}")
    print(f"  收藏索引: {get_starred_index_path()}")
    print(f"  状态文件: {get_state_file_path()}")


if __name__ == "__main__":
    # 测试路径解析
    print_path_info()
