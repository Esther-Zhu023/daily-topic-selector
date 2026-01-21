#!/bin/bash
# 自动整理脚本（后台静默运行）

SKILL_DIR="$HOME/Downloads/daily-topic-selector"
LOG_FILE="$SKILL_DIR/data/auto_process.log"

# 切换目录
cd "$SKILL_DIR/scripts" || exit 1

# 记录时间（仅当有操作时才写入，避免日志爆炸）
# 心跳检测（调试用，证明我在运行）
echo "Heartbeat: $(date)" >> "$SKILL_DIR/data/heartbeat.log"

# 我们先运行脚本捕获输出
# 使用绝对路径运行 python3，防止环境变量缺失
PYTHON_CMD="/usr/bin/python3"
OUTPUT=$($PYTHON_CMD process_marked_items.py 2>&1)

# 检查是否有实际操作
# 脚本如果执行了归档或收藏，会输出 "📦 归档" 或 "⭐ 收藏"
if echo "$OUTPUT" | grep -qE "📦 归档|⭐ 收藏"; then
    echo "========================================" >> "$LOG_FILE"
    echo "自动整理时间: $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
    echo "$OUTPUT" >> "$LOG_FILE"
    echo "✅ 已完成整理" >> "$LOG_FILE"
fi
