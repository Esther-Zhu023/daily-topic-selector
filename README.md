# 每日选题助手

自动监控多个内容源，发现值得创作的话题。

## 快速开始

### 1. 安装skill

Skill已经安装在：`~/.claude/skills/daily-topic-selector/`

### 2. 配置定时任务（可选）

```bash
# 复制launchd配置到系统目录
cp ~/.claude/skills/daily-topic-selector/com.user.daily-topic-selector.plist \
   ~/Library/LaunchAgents/

# 加载定时任务
launchctl load ~/Library/LaunchAgents/com.user.daily-topic-selector.plist

# 验证是否加载成功
launchctl list | grep daily-topic
```

配置后，系统会在每天早上9点自动抓取更新。

### 3. 使用

#### 手动抓取更新

```
你：检查今天的更新

Claude会执行抓取脚本，报告新文章。
```

#### 请求选题推荐

```
你：今天值得写什么？

Claude会分析最近采集的内容，推荐3-5个选题。
```

## 监控的内容源

- **James Clear 3-2-1**: 每周newsletter，思维方式和习惯
- **Ben's Bites**: 每日AI行业动态
- **Wait But Why**: 深度长文，科技和人生话题
- **Hacker News**: 技术社区热门讨论（前30条）
- **Product Hunt**: 昨天的top新产品（前10个）

## 自定义配置

编辑 `config/sources.json` 可以：
- 启用/禁用某个来源（`"enabled": true/false`）
- 调整抓取频率（`"check_interval_hours"`）
- 调整抓取数量限制（`"limit"`）

示例：

```json
{
  "id": "hackernews",
  "name": "Hacker News",
  "url": "https://news.ycombinator.com/",
  "type": "aggregator",
  "parser": "hackernews",
  "enabled": true,
  "check_interval_hours": 24,
  "limit": 30
}
```

## 添加新的内容源

1. 在 `config/sources.json` 添加配置
2. 在 `scripts/parsers/` 创建对应的解析器
3. 在 `scripts/fetch_updates.py` 的 `PARSERS` 字典中注册

解析器返回格式：

```python
[
    {
        "url": "文章URL",
        "title": "标题",
        "summary": "摘要（可选）"
    }
]
```

## 查看采集历史

```bash
cat ~/.claude/skills/daily-topic-selector/data/content_log.md
```

或在Claude Code中：

```
你：显示最近的采集记录
```

## 故障排查

### 定时任务不执行

```bash
# 查看状态
launchctl list | grep daily-topic

# 查看错误日志
cat ~/.claude/skills/daily-topic-selector/data/cron.error.log

# 手动触发测试
launchctl start com.user.daily-topic-selector
```

### 抓取失败

```bash
# 手动执行抓取脚本，查看详细输出
cd ~/.claude/skills/daily-topic-selector/scripts
python3 fetch_updates.py
```

常见原因：
- 网络连接问题
- 目标网站结构变化（需要更新解析器）
- curl不可用

## 版本

v1.0 - 2025-12-24

## 技术架构

- **Python 3**: 核心脚本
- **curl**: 网页抓取
- **正则表达式**: HTML解析
- **launchd**: macOS定时任务
- **JSON**: 配置和状态管理
- **Markdown**: 日志格式

详见 `SKILL.md` 获取完整技术文档。
