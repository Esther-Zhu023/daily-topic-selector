#!/bin/bash
# ============================================================
# 每日自动抓取 + macOS通知 + Obsidian集成
# v2.7 - 兼容周刊工作流
# ============================================================

SKILL_DIR="$HOME/.claude/skills/daily-topic-selector"
LOG_FILE="$SKILL_DIR/data/auto_run.log"
OUTPUT_DIR="$HOME/乔木新知识库/01.inbox/素材索引"

# 记录开始时间
echo "========================================" >> "$LOG_FILE"
echo "自动运行开始: $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"

# 切换到scripts目录
cd "$SKILL_DIR/scripts" || exit 1

# 运行抓取脚本
python3 fetch_updates.py >> "$LOG_FILE" 2>&1
EXIT_CODE=$?

# 计算当前周数，构建周刊文件路径
YEAR=$(date '+%Y')
WEEK=$(date '+%V' | sed 's/^0//')
WEEKLY_FILE="$OUTPUT_DIR/${YEAR}-第${WEEK}周.md"

# 检查是否成功
if [ $EXIT_CODE -eq 0 ]; then
    # 统计新文章数量
    NEW_COUNT=$(tail -20 "$LOG_FILE" | grep "总计发现" | tail -1 | grep -oE "[0-9]+ 篇" | grep -oE "[0-9]+")

    if [ -z "$NEW_COUNT" ]; then
        NEW_COUNT=0
    fi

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
