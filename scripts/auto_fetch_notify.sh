#!/bin/bash
# ============================================================
# 每日自动抓取 + macOS通知 + Obsidian集成
# v2.7 - 兼容周刊工作流
# ============================================================

SKILL_DIR="$HOME/Downloads/daily-topic-selector"
LOG_FILE="$SKILL_DIR/data/auto_run.log"
# 从config/paths.json读取输出目录，如果读取失败则使用默认值
CONFIG_PATH="$SKILL_DIR/config/paths.json"
if [ -f "$CONFIG_PATH" ]; then
    # 使用python简单解析json
    OUTPUT_DIR=$(python3 -c "import json, os; print(os.path.expanduser(json.load(open('$CONFIG_PATH'))['output_base_dir']))")
else
    OUTPUT_DIR="/Volumes/ORICO/esther/01.inbox/素材索引"
fi

# 记录开始时间
echo "========================================" >> "$LOG_FILE"
echo "自动运行开始: $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"

# 切换到scripts目录
cd "$SKILL_DIR/scripts" || exit 1

# 0. 先处理已标记的旧条目 (自动归档)
echo "Running process_marked_items.py..." >> "$LOG_FILE"
python3 process_marked_items.py >> "$LOG_FILE" 2>&1

# 1. 运行抓取脚本
echo "Running fetch_updates.py..." >> "$LOG_FILE"

# 使用临时文件捕获输出以准确获取新文章数量
RUN_LOG=$(mktemp)
python3 fetch_updates.py > "$RUN_LOG" 2>&1
EXIT_CODE=$?

# 将临时日志追加到主日志
cat "$RUN_LOG" >> "$LOG_FILE"

# 2. 运行自动翻译脚本 (确保全中文)
if [ $EXIT_CODE -eq 0 ]; then
    echo "Running auto_translate_weekly.py..." >> "$LOG_FILE"
    python3 auto_translate_weekly.py >> "$LOG_FILE" 2>&1
fi

# 计算当前周数，构建周刊文件路径
YEAR=$(date '+%Y')
WEEK=$(date '+%V' | sed 's/^0//')
WEEKLY_FILE="$OUTPUT_DIR/${YEAR}-第${WEEK}周.md"

# 检查是否成功
if [ $EXIT_CODE -eq 0 ]; then
    # 从本次运行的日志中提取新文章数量
    # 查找 "✅ 发现 X 篇新文章" 或 "✨ 总计发现 X 篇新文章"
    # 优先匹配总计发现
    NEW_COUNT=$(grep "✨ 总计发现" "$RUN_LOG" | grep -oE "[0-9]+")
    
    if [ -z "$NEW_COUNT" ]; then
        # 如果没有总计行，尝试匹配单个来源的发现行（累加？或者取最后一行？）
        # fetch_updates.py 总是会输出 "总计发现" 如果有新文章，或者 "没有发现新文章"
        # 检查是否输出 "没有发现新文章"
        if grep -q "没有发现新文章" "$RUN_LOG"; then
            NEW_COUNT=0
        else
            # 可能是部分成功，尝试从 success count 获取
            NEW_COUNT=0
        fi
    fi
    
    # 清理临时文件
    rm "$RUN_LOG"

    if [ "$NEW_COUNT" -gt 0 ]; then
        # 快速通知（通知中心）
        osascript -e "display notification \"发现 $NEW_COUNT 篇新文章，已同步到素材库\" with title \"📚 每日选题助手\" sound name \"Glass\""

        # 可交互对话框（带打开按钮）
        if [ -n "$WEEKLY_FILE" ] && [ -f "$WEEKLY_FILE" ]; then
            # URL编码文件路径
            ENCODED_PATH=$(echo "$WEEKLY_FILE" | sed 's/ /%20/g')
            osascript <<EOF
tell application "System Events"
    activate
    set userChoice to button returned of (display dialog "发现 $NEW_COUNT 篇新文章！

📊 已更新本周索引
📂 $(basename "$WEEKLY_FILE")" buttons {"稍后查看", "打开 Obsidian"} default button "打开 Obsidian" with title "📚 每日选题助手" with icon note)

    if userChoice is "打开 Obsidian" then
        # 使用 Obsidian URI 协议打开文件（需要 Vault 已建立索引）
        do shell script "open 'obsidian://open?path=$ENCODED_PATH'"
    end if
end tell
EOF
        fi

        echo "✅ 成功: 发现 $NEW_COUNT 篇新文章" >> "$LOG_FILE"
    else
        # 无新文章通知（对话框 + 通知中心）
        osascript -e "display notification \"今日暂无新内容\" with title \"📚 每日选题助手\""
        osascript -e "display dialog \"今日暂无新内容\\n\\n所有信息源均已检查\" with title \"📚 每日选题助手\" buttons {\"知道了\"} default button \"知道了\" giving up after 10"
        echo "ℹ️  今日无新文章" >> "$LOG_FILE"
    fi
else
    # 发送失败通知
    osascript -e "display notification \"抓取过程出现错误，请查看日志\" with title \"⚠️  每日选题助手\" sound name \"Basso\""
    echo "❌ 失败: 退出码 $EXIT_CODE" >> "$LOG_FILE"
fi

echo "结束时间: $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"
