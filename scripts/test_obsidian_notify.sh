#!/bin/bash
# 测试Obsidian集成通知
# v2.0 - 动态路径

SKILL_DIR="$HOME/Downloads/daily-topic-selector"
CONFIG_PATH="$SKILL_DIR/config/paths.json"

# 获取输出目录
if [ -f "$CONFIG_PATH" ]; then
    OUTPUT_DIR=$(python3 -c "import json, os; print(os.path.expanduser(json.load(open('$CONFIG_PATH'))['output_base_dir']))")
else
    OUTPUT_DIR="/Volumes/ORICO/esther/01.inbox/素材索引"
fi

# 计算当前周文件
YEAR=$(date '+%Y')
WEEK=$(date '+%V' | sed 's/^0//')
WEEKLY_FILE="$OUTPUT_DIR/${YEAR}-第${WEEK}周.md"

# 确保目录和文件存在(用于测试)
mkdir -p "$OUTPUT_DIR"
if [ ! -f "$WEEKLY_FILE" ]; then
    echo "# 测试周刊 ${YEAR}-第${WEEK}周" > "$WEEKLY_FILE"
    echo "- [ ] 测试条目" >> "$WEEKLY_FILE"
fi

NEW_COUNT=4

echo "🧪 测试场景：发现 $NEW_COUNT 篇新文章"
echo "📂 周刊路径：$WEEKLY_FILE"

# 快速通知（通知中心）
osascript -e "display notification \"发现 $NEW_COUNT 篇新文章，已同步到素材库\" with title \"📚 每日选题助手\" sound name \"Glass\""

# 可交互对话框（带打开按钮）
if [ -f "$WEEKLY_FILE" ]; then
    echo "✅ 周刊文件存在，弹出交互对话框..."

    # URL编码文件路径
    ENCODED_PATH=$(echo "$WEEKLY_FILE" | sed 's/ /%20/g')

    osascript <<EOF
tell application "System Events"
    activate
    set userChoice to button returned of (display dialog "发现 $NEW_COUNT 篇新文章！

📊 已更新本周索引
📂 $(basename "$WEEKLY_FILE")" buttons {"稍后查看", "打开 Obsidian"} default button "打开 Obsidian" with title "📚 每日选题助手" with icon note)

    if userChoice is "打开 Obsidian" then
        # 使用 Obsidian URI 协议打开文件
        do shell script "open 'obsidian://open?path=$ENCODED_PATH'"
    end if
end tell
EOF
    echo "✅ 用户选择已执行"
else
    echo "❌ 周刊文件不存在: $WEEKLY_FILE"
fi
