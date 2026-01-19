#!/bin/bash
# 测试Obsidian集成通知

WEEKLY_FILE="$HOME/乔木新知识库/03.项目/AI不插电/素材索引/2026-第1周.md"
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
        do shell script "open 'obsidian://open?path=$ENCODED_PATH'"
    end if
end tell
EOF
    echo "✅ 用户选择已执行"
else
    echo "❌ 周刊文件不存在: $WEEKLY_FILE"
fi
