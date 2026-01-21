#!/bin/bash
# 一键安装自动整理服务

INSTALL_DIR="$HOME/daily-topic-engine"
SOURCE_DIR="$HOME/Downloads/daily-topic-selector"

PLIST_NAME="com.zhuxiaolin.daily-topic-processor.plist"
SOURCE_PLIST="$SOURCE_DIR/scripts/$PLIST_NAME"
TARGET_LAUNCH_DIR="$HOME/Library/LaunchAgents"
TARGET_PLIST="$TARGET_LAUNCH_DIR/$PLIST_NAME"

echo "🔧 开始安装自动整理服务..."

# 1. 准备安装目录（避开 Downloads 权限限制）
echo "  📂 创建/更新安装目录: $INSTALL_DIR"
mkdir -p "$INSTALL_DIR"
cp -r "$SOURCE_DIR/config" "$INSTALL_DIR/"
cp -r "$SOURCE_DIR/data" "$INSTALL_DIR/"
cp -r "$SOURCE_DIR/scripts" "$INSTALL_DIR/"

# 2. 修正脚本中的路径
echo "  ✏️  修正路径配置..."
AUTO_PROCESS_SCRIPT="$INSTALL_DIR/scripts/auto_process.sh"
# 使用 sed 替换 SKILL_DIR
sed -i '' "s|SKILL_DIR=.*|SKILL_DIR=\"$INSTALL_DIR\"|g" "$AUTO_PROCESS_SCRIPT"
chmod +x "$AUTO_PROCESS_SCRIPT"

# 3. 修正 plist 中的路径
INSTALLED_PLIST="$INSTALL_DIR/scripts/$PLIST_NAME"
cp "$SOURCE_PLIST" "$INSTALLED_PLIST"
sed -i '' "s|/Users/zhuxiaolin/Downloads/daily-topic-selector|$INSTALL_DIR|g" "$INSTALLED_PLIST"

# 4. 卸载旧服务
if launchctl list | grep -q "com.zhuxiaolin.daily-topic-processor"; then
    echo "  🔄 卸载旧服务..."
    launchctl unload "$TARGET_PLIST" 2>/dev/null
fi

# 5. 复制 plist 并加载
echo "  📄 安装配置文件..."
cp "$INSTALLED_PLIST" "$TARGET_PLIST"

echo "  🚀 启动服务..."
launchctl load "$TARGET_PLIST"

# 6. 验证
if launchctl list | grep -q "com.zhuxiaolin.daily-topic-processor"; then
    echo "✅ 安装成功！"
    echo "   - 运行位置: $INSTALL_DIR"
    echo "   - 频率: 每 30 秒"
    echo "   - 日志: $INSTALL_DIR/data/auto_process.log"
else
    echo "❌ 安装失败，请检查报错信息。"
fi
