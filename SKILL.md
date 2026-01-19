---
name: daily-topic-selector
description: 每日选题助手 - 监控Import AI、Hacker News、James Clear、Wait But Why、Product Hunt等高质量内容源，自动采集最新文章并推荐值得创作的话题。Use when user requests to check updates, fetch latest articles, or get topic recommendations. Triggers include "检查今天的更新", "抓取最新文章", "今天值得写什么", "推荐选题".
---

# 每日选题助手

## 版本历史

### v2.12 (2026-01-12) - 全量翻译修复 🌐

**问题**：翻译只处理新增条目，历史英文标题被遗漏，导致周刊中大量英文标题未翻译。

**根因分析**：
- 脚本输出"新增条目数: 2"，Claude误解为只翻译这2条
- SKILL.md说"找到所有纯英文标题"，但没有明确定义"所有"的范围

**解决方案**：
1. **明确翻译范围**：翻译周刊中**所有未翻译的英文标题**，不仅是新增的
2. **定义"未翻译"**：标题不包含" / "分隔符的都是未翻译
3. **检测逻辑**：
   - ✅ 已翻译：`**标题**: English Title / 中文翻译`
   - ❌ 未翻译：`**标题**: English Title`（不含" / "）

**设计哲学**：
- **消除歧义**：明确定义什么需要翻译，而非依赖Claude推断
- **全量处理**：每次抓取后扫描整个周刊，确保无遗漏
- **幂等性**：已翻译的不会重复处理

**效果**：
- **改进前**：抓取2篇 → 只翻译2篇 → 历史50篇英文标题被忽略
- **改进后**：抓取2篇 → 扫描全文 → 翻译所有52篇未翻译标题

### v2.11 (2026-01-11) - 强制翻译执行机制 🚨

**问题**：抓取完成后Claude经常忘记执行翻译步骤，导致周刊中大量英文标题未翻译。

**解决方案**：
1. **脚本输出强制指令**：
   - `fetch_updates.py` 末尾输出 `CLAUDE_ACTION_REQUIRED: TRANSLATE_TITLES`
   - 明确显示待翻译文件路径和条目数
   - 输出完整的翻译执行步骤

2. **SKILL.md 强调**：
   - 模式A流程中标注 🚨 强制翻译
   - 明确说明"不可跳过"
   - 增加警告提示

**设计哲学**：
- **显式优于隐式**：用明确的指令触发行为，而非依赖Claude"记得"
- **机器可读**：`CLAUDE_ACTION_REQUIRED` 作为标准触发词
- **无法忽略**：醒目的分隔线和大写关键词

**效果**：
- **改进前**：抓取13篇 → 报告数量 → 忘记翻译
- **改进后**：抓取13篇 → 看到强制指令 → 立即执行翻译

### v2.10 (2026-01-10) - AI相关性智能过滤 🧹

**问题**：Hacker News等综合平台"全吞"模式，大量与AI无关的内容进入周刊：
- 铁路新闻（Caltrain区域铁路）
- 游戏硬件（RTX 5090配树莓派）
- 政治新闻、体育赛事等

**解决方案**：延续v2.7设计哲学——**脚本负责采集，Claude负责智能**

**工作流升级**：
```
采集 → 智能过滤（新增）→ 翻译 → 阅读
```

**过滤标准**：
- **保留**：AI/ML、编程、创业、认知科学、设计、科技动态
- **删除**：政治、体育、纯硬件、交通基建、娱乐八卦

**设计哲学**：
- **零代码改动**：过滤逻辑由Claude执行，可根据上下文灵活判断
- **符合v2.7原则**：机械的事交给脚本，智能的事交给AI
- **用户体验优先**：减少80%噪音，聚焦真正感兴趣的内容

**效果**：
- **改进前**：抓取30篇 → 其中20篇无关 → 手动跳过
- **改进后**：抓取30篇 → 自动过滤 → 只剩10篇精选

### v2.9 (2026-01-06) - 完整历史记录修复 📚

**核心改进**：
1. **恢复 content_log.md 更新**：
   - 修复自v2.2后停止更新的bug
   - 所有抓取的文章自动追加到 content_log.md
   - **只增不减**，永久保存完整历史

2. **双轨存储架构**：
   - **content_log.md** - 完整历史档案（所有文章，永不删除）
   - **周刊文件** - 工作队列（待处理文章，会被修改）
   - **archived/** - 归档存储（已读-不感兴趣）
   - **⭐️收藏精选.md** - 精选库（值得收藏）

3. **设计哲学：关注点分离**：
   - content_log.md = "档案馆"（查历史、搜索、统计）
   - 周刊 = "工作台"（当前任务、标记处理）
   - 归档 = "冷存储"（已读内容）
   - 收藏 = "精选库"（反复阅读）

**问题回顾**：
- **改进前**：v2.2迁移到周刊工作流后，content_log.md 停止更新，历史记录缺失
- **改进后**：双轨存储，既有灵活的工作队列，又有完整的永久档案

**效果**：
- ✅ 完整历史可追溯（content_log.md）
- ✅ 工作流更清晰（周刊 = 待办事项）
- ✅ 数据永不丢失（只增不减）

### v2.8 (2026-01-06) - 智能翻译 + HN优化 🌐

**核心改进**：
1. **自动翻译标题**（核心功能）：
   - 抓取完成后，Claude自动翻译所有英文标题
   - 格式：`English Title / 中文翻译`
   - 保持技术术语准确性（Transformer、AGI等保留原文）
   - 使用Edit工具批量处理，高效准确

2. **HackerNews数量优化**：
   - 限制从30篇降至8篇（减少73%噪音）
   - 只保留最热门话题，提高信噪比
   - 聚焦质量而非数量

3. **工作流简化**：
   - 抓取 → 自动翻译 → 直接阅读
   - 无需手动请求翻译
   - 一步到位，零摩擦

**设计哲学**：
- **自动化重复任务** - 让AI做它最擅长的事（翻译）
- **降低认知负担** - 双语标题，中文读者友好
- **精准 > 数量** - 8篇精选好过30篇噪音
- **即时可用** - 抓取即翻译，无需二次处理

**效果提升**：
- **改进前**：抓取30篇HN → 手动请求翻译 → 等待处理
- **改进后**：抓取8篇HN → 自动翻译 → 立即阅读

### v2.4 (2026-01-05) - Checkbox工作流优化 ✅

**核心改进**：
1. **Obsidian友好的Checkbox格式**：
   - 所有新抓取的素材自动添加checkbox `- [ ]`
   - 在Obsidian中可以点击切换 `[ ]` ↔ `[x]`
   - 后续字段自动缩进对齐，视觉清爽

2. **极简标记系统**（只需两个操作）：
   - **点击checkbox** `[x]` → 已读/不感兴趣（自动归档）
   - **添加⭐️** → 收藏（转移到收藏库）
   - 消除了4种emoji标记的复杂性

3. **自动化处理脚本**：
   - `process_marked_items.py` - 一键处理所有标记
   - `- [x]` 无emoji → 按周归档到 `archived/2026-W02.md`
   - `- [x] ⭐️` → 转移到 `⭐️收藏精选.md`
   - `- [ ]` → 保持原位（待处理）

4. **格式迁移工具**：
   - `migrate_to_checkbox_format.py` - 将旧格式转换为新格式
   - 自动备份原文件（.md.backup）
   - 向后兼容，无需手动修改

**设计哲学**：
- **简化是最高形式的复杂** - 用两个维度替代4种emoji
- **消除特殊情况** - checkbox状态 + 可选emoji，统一处理逻辑
- **降低标记成本** - Obsidian点击 vs 手动输入emoji
- **自动化归档** - 减少手动整理，聚焦阅读和创作

**效果提升**：
- **改进前**：手动输入4种emoji（⭐️📒✅❌），需要记忆含义
- **改进后**：点击checkbox + 可选⭐️，自动归档和转移

### v2.3 (2026-01-03) - LLM增强推荐 🤖✨

**核心改进**：
1. **智能翻译**：
   - Claude 自动翻译所有英文标题为中文
   - 保持技术术语准确性（如 Transformer、AGI 等保留原文）
   - 格式：`英文标题 / 中文翻译`

2. **综合评分系统**：
   - **兴趣匹配度** (0-5⭐)：与用户AI兴趣的相关度
   - **深度潜力** (0-5⭐)：内容的深度和洞察价值
   - **写作可行性** (0-5⭐)：素材是否充足、角度是否清晰
   - **总分** = 兴趣×0.4 + 深度×0.4 + 可行性×0.2

3. **中文推荐理由**：
   - 为什么值得写、能带来什么价值、时机为什么好
   - 提供乔木风格的写作大纲（开头/核心观点/类比/结尾）
   - 所有推荐全中文呈现，易读易懂

4. **双文件输出**：
   - `recommendations.md` - 原始英文推荐（供参考）
   - `recommendations_enhanced.md` - 增强版中文推荐（主要使用）

**设计哲学**：
- **充分利用 LLM 能力**：翻译、打分、写作建议，而非硬编码规则
- **用户友好**：中文推荐，直接可用，无需二次加工
- **保留原始数据**：英文版仍保留，供需要时查看

**效果提升**：
- **改进前**：英文推荐 + 简单模板，需要手动翻译理解
- **改进后**：中文推荐 + 综合打分 + 写作大纲，立即可写

### v2.2 (2026-01-03) - 路径配置化重构 🏗️

**核心改进**：
1. **输出路径配置化**：
   - 新增 `config/paths.json` 统一管理所有输出路径
   - 所有用户可见文件迁移到 `~/乔木新知识库/01.inbox/素材索引/`
   - 内部状态文件（`state.json`）保留在技能目录

2. **代码架构优化**：
   - 新增 `scripts/shared/path_utils.py` 公共路径工具模块
   - 消除所有硬编码路径，实现配置化
   - 向后兼容：若配置文件不存在，自动回退到默认路径

3. **文件组织哲学**：
   - **关注点分离**：技术细节 vs 用户输出
   - **单一真相源**：所有路径配置集中在一处
   - **用户友好**：输出文件在知识库中，便于管理和访问

**修改的文件**：
- `config/paths.json` - 新增
- `scripts/shared/path_utils.py` - 新增
- `fetch_updates.py` - 路径配置化
- `recommend_topics.py` - 路径配置化
- `generate_weekly_index.py` - 路径配置化
- `generate_starred_index.py` - 路径配置化

**效果提升**：
- **改进前**：输出文件分散在技能目录和知识库两个位置
- **改进后**：所有输出集中在知识库 `01.inbox/素材索引/`，统一管理

### v2.1 (2026-01-03) - 推荐体验优化 + 自动通知 🔔

**核心改进**：
1. **推荐引擎增强**：
   - 标题带有直接可点击的Markdown链接
   - 根据来源类型自动添加上下文说明：
     - 💬 HN排名信息（如"HN排名#10"）
     - 📄 HuggingFace论文标注
     - 🎙️ Import AI深度分析标识
     - 📰 TLDR AI快讯说明
   - 无需手动复制URL，点击即可阅读原文

2. **自动运行 + macOS通知**：
   - 新增 `auto_fetch_notify.sh` 包装脚本
   - 每天早9点自动抓取最新内容
   - 通过macOS Notification Center推送通知：
     - ✅ 有新文章：显示数量
     - ℹ️  无新文章：友好提示
     - ❌ 失败时：提醒查看日志
   - 日志记录到 `data/auto_run.log`

3. **launchd配置升级**：
   - 添加环境变量配置（支持conda/virtualenv）
   - 独立日志文件（`launchd.log`, `launchd_error.log`）
   - 手动测试命令：`launchctl start com.user.daily-topic-selector`

**效果提升**：
- **改进前**：推荐只有标题和URL，需要手动复制链接
- **改进后**：标题可点击 + 来源上下文 + 每日自动通知

### v2.0 (2025-12-27) - 智能推荐升级 🎯

**重大改进**：
1. **用户偏好系统**：新增 `config/user_preferences.json`，支持个性化过滤
   - 主要兴趣关键词（AI、LLM、AGI等50+关键词）
   - 次要兴趣（工程哲学、产品设计、创业故事）
   - 排除主题（DevOps、基础设施等）

2. **智能过滤算法**：
   - 从112篇文章 → 自动筛选到38篇AI相关（减少66%噪音）
   - 兴趣匹配评分：主要兴趣+3分，次要+1分
   - 深度评分：Import AI(5分)、HF Papers(4分)、Wait But Why(5分)

3. **主题聚类**：
   - AI模型与算法
   - AI应用与工具
   - AI政策与伦理
   - AI哲学与认知
   - 工程哲学
   - 创业与产品

4. **乔木风格推荐模板**：
   每个推荐包含：
   - 开头句式（"你有没有想过..."）
   - 核心观点模板（"本质不是X，而是Y"）
   - 类比句式（"就像...也是..."）
   - 结尾升华（"技术的价值不在于..."）

**效果对比**：
- **改进前**：推荐所有112篇，包含大量Linux、数据库、网络等无关内容
- **改进后**：精准推荐38篇AI方向，每个推荐都有写作角度建议

### v1.0 (2025-12-24) - 初始版本

基础功能：内容抓取、URL去重、简单推荐

---

## 概述

这个skill帮助用户发现每日值得创作的话题。通过监控多个内容源（newsletter、博客、社区），自动采集最新文章并**基于用户偏好**提供个性化选题建议。

**核心功能**：
1. **内容监控**：自动抓取 Import AI、Hugging Face Papers、Hacker News、James Clear、Wait But Why、Product Hunt 等高质量信息源
2. **URL去重**：记录已见过的文章，只关注新内容
3. **智能过滤**：基于用户兴趣自动过滤无关内容（v2.0新增）
4. **主题聚类**：将文章按主题分类，便于发现选题方向（v2.0新增）
5. **乔木风格推荐**：每个推荐包含写作角度模板（v2.0新增）

**当前信息源**：
- 🤖 **Import AI** (周更) - Anthropic 联创 Jack Clark 的深度时事通讯，AI 政策与研究方向
- 📄 **Hugging Face Papers** (日更) - 社区投票的热门 AI 论文
- 📰 **Hacker News** (日更) - 技术社区热门话题，工程哲学与设计思考
- 💡 **James Clear 3-2-1** (周更) - 认知方法论与生活智慧
- 📝 **Wait But Why** (不定期) - 深度长文，科技、人生、社会议题
- 🚀 **Product Hunt** (日更) - 新产品发布

**技能目录**：`~/.claude/skills/daily-topic-selector/`
**输出目录**：`~/乔木新知识库/01.inbox/素材索引/`（v2.2 配置化）

---

## 使用模式

### 模式A：抓取更新 + 自动翻译 (v2.11升级)

**触发词**：
- "检查今天的更新"
- "抓取最新文章"
- "更新内容库"

**执行流程**：
1. 执行抓取脚本 `fetch_updates.py`
2. 🚨 **强制全量翻译**（脚本输出会显示 `CLAUDE_ACTION_REQUIRED: TRANSLATE_TITLES`）：
   - **这一步是强制性的，Claude必须立即执行，不可跳过**
   - Claude需要：
     1. 读取周刊文件（脚本输出的路径）
     2. 扫描**整个文件**，找到所有**未翻译**的英文标题
     3. **未翻译的定义**：标题行不包含" / "分隔符
        - ❌ 未翻译：`**标题**: The Future of AI`
        - ✅ 已翻译：`**标题**: The Future of AI / AI的未来`
     4. 翻译所有未翻译标题，格式：`English Title / 中文翻译`
     5. 用Edit工具批量写回（每次处理5-10个，避免超时）
   - 翻译规范：
     - 技术术语保留原文：Transformer, AGI, LLM, API, SDK
     - 专有名词保留原文：Claude, OpenAI, GPT
     - 用简洁口语化中文，不用书面语
3. 报告：新发现文章数 + 本次翻译数 + 翻译完成状态

**⚠️ 关键**：翻译范围是**整个周刊中所有未翻译的标题**，不仅仅是本次新增的！

**示例**：
```
用户：检查今天的更新

Claude：
🔍 正在检查各个内容源的更新...

[执行 fetch_updates.py]

✅ 发现 8 篇新文章：

📧 Newsletter (3篇):
- James Clear: 3-2-1: december-24-2025
- Ben's Bites: AI Safety Updates
- Ben's Bites: New Models Released

📰 Hacker News (3篇):
- Show HN: I built a...
- Ask HN: What are you working on?
- The future of AI agents

🚀 Product Hunt (2篇):
- SuperApp - All-in-one productivity
- CodeAssist - AI coding assistant

💾 已保存到素材库：~/.claude/skills/daily-topic-selector/data/content_log.md
```

### 模式B：推荐选题（v2.2升级 - 智能翻译）

**触发词**：
- "今天值得写什么"
- "推荐选题"
- "有什么好话题"

**执行流程**（v2.2 智能翻译 + 综合打分）：
1. **基础推荐生成** (Python脚本)：
   - 加载用户偏好 `config/user_preferences.json`
   - 读取最近 3 天的 content_log.md（原始素材）
   - 智能过滤：按用户兴趣筛选文章
   - 主题聚类：按6大主题分类
   - 深度评分：兴趣匹配分 + 深度分

2. **LLM增强处理** (Claude自动执行)：
   - 读取脚本生成的原始推荐
   - **翻译标题**：所有英文标题翻译成中文
   - **综合打分**：
     - 兴趣匹配度（0-5⭐）
     - 深度潜力（0-5⭐）
     - 写作可行性（0-5⭐）
     - 总分 = 三项加权平均
   - **生成中文推荐理由**：为什么值得写、如何切入
   - **提供写作大纲**：开头、核心、类比、结尾的具体建议

3. **输出增强版推荐**：
   - 保存到 `recommendations_enhanced.md`（中文版）
   - 保留原始 `recommendations.md`（英文版，供参考）

**推荐逻辑（v2.0）**：
1. **兴趣过滤**（第一轮筛选）
   - 主要兴趣关键词匹配：+3分
   - 次要兴趣关键词匹配：+1分
   - 排除关键词匹配：直接过滤

2. **深度评分**（第二轮排序）
   - Import AI：+5分（深度政策分析）
   - Hugging Face Papers：+4分（研究前沿）
   - Wait But Why：+5分（深度思考）
   - HN包含"why/philosophy/design"：+2分
   - 标题长度>50字符：+1分

3. **主题聚类**（第三轮组织）
   - AI模型与算法：transformer、training、inference等
   - AI应用与工具：agent、coding assistant、workflow等
   - AI政策与伦理：safety、alignment、regulation等
   - AI哲学与认知：reasoning、consciousness、emergence等
   - 工程哲学：design、architecture、senior等
   - 创业与产品：startup、bootstrapped、revenue等

**快速推荐命令**：
```bash
cd ~/.claude/skills/daily-topic-selector/scripts
python3 recommend_topics.py
```

**配置用户偏好**：
编辑 `config/user_preferences.json`：
```json
{
  "user_profile": {
    "interests": ["AI", "LLM", "AGI", "AI Safety", ...],
    "secondary_interests": ["Engineering Philosophy", "Product Design"],
    "excluded_topics": ["DevOps", "Infrastructure"]
  },
  "content_filters": {
    "ai_keywords": ["GPT", "Claude", "Transformer", ...],
    "exclude_keywords": ["Kubernetes", "Docker Swarm", ...]
  }
}
```

**示例**：
```
用户：今天值得写什么？

Claude：
💡 基于最近3天采集的内容，这里有3个值得写的选题：

## 1. AI Safety的现实困境（热点 + 深度）

**为什么推荐**：
- Ben's Bites连续2天提到AI安全话题
- Hacker News有相关讨论（200+评论）
- 当前热度高，但缺少通俗解读

**可以结合的素材**：
- Ben's Bites: "AI Safety Updates" (2025-12-23)
- HN: "The future of AI agents" (2025-12-24)

**切入角度**：
- 不要讲抽象的"对齐问题"
- 从具体案例入手：AI助手的错误决策
- 类比：就像教小孩，规则设计很重要
- 落脚点：普通人如何理解和应对AI的局限性

---

## 2. 从产品设计看认知负荷（实用 + 洞察）

**为什么推荐**：
- Product Hunt昨天有一个"All-in-one"产品
- James Clear最近讲了"用伟大方式对待小事"
- 可以结合成：为什么简单产品更好用

**可以结合的素材**：
- Product Hunt: "SuperApp" (2025-12-23)
- James Clear: 3-2-1 (2025-12-18)

**切入角度**：
- SuperApp想做All-in-one，但用户真的需要吗？
- 引用James Clear：专注做好一件事
- 延伸到生活：少即是多的智慧

---

## 3. Show HN背后的创作动力（认知）

**为什么推荐**：
- HN最近有多个"Show HN"项目
- 可以探讨：为什么有人愿意公开展示作品
- 结合Wait But Why的深度风格

**可以结合的素材**：
- HN: "Show HN: I built a..." (2025-12-24)

**切入角度**：
- 公开展示 vs 完美主义
- 社区反馈的价值
- Done is better than perfect
```

---

### 模式C：处理已标记素材（v2.4新增）⭐

**触发场景**：
- 在Obsidian中阅读周刊文件
- 用checkbox和emoji标记素材
- 运行处理脚本自动归档和转移

**标记规则**：
```markdown
- [ ] **标题**: ... → 待处理（保持原位）
- [x] **标题**: ... → 已读-不感兴趣（归档到archived/）
- [x] ⭐ **标题**: ... → 已读-收藏（转移到⭐️收藏精选.md）
```

**执行命令**：
```bash
cd ~/.claude/skills/daily-topic-selector/scripts
python3 process_marked_items.py
```

**处理逻辑**：
1. 扫描所有周刊文件（`2026-第N周.md`）
2. 识别标记状态：
   - `[x]` 无emoji → 按周归档到 `archived/2026-W02.md`
   - `[x] ⭐️` → 转移到 `⭐️收藏精选.md`
   - `[ ]` → 保持原位
3. 更新原文件，移除已处理条目
4. 输出处理统计

**示例输出**：
```
🔍 扫描 2 个周刊文件...

📄 处理 2026-第2周.md...
  📦 归档 15 条到 2026-W02.md
  ⭐ 收藏 3 条到 ⭐️收藏精选.md
  ✅ 已更新原文件

==================================================
✨ 处理完成！
  📦 归档: 15 条
  ⭐ 收藏: 3 条
```

**设计哲学**：
- **降低标记成本** - 点击checkbox比输入emoji更快
- **自动化归档** - 无需手动整理，专注阅读
- **保持追溯** - 归档按周组织，可随时查看
- **极简操作** - 只需两个维度：checkbox + 可选⭐️

**迁移旧格式**：
如果有旧格式文件（没有checkbox），运行迁移脚本：
```bash
cd ~/.claude/skills/daily-topic-selector/scripts
python3 migrate_to_checkbox_format.py
```

---

## Workflow详解

### 步骤0：理解用户意图

读取用户消息，判断是：
- **模式A**（抓取更新）：包含"检查"、"抓取"、"更新"等关键词
- **模式B**（推荐选题）：包含"推荐"、"选题"、"值得写"等关键词
- **模式C**（处理标记）：包含"归档"、"处理标记"、"清理"等关键词

### 步骤1：执行对应操作

**如果是模式A（抓取更新）**：

```bash
cd ~/.claude/skills/daily-topic-selector/scripts
python3 fetch_updates.py
```

脚本会：
1. 读取config/sources.json，遍历所有enabled的源
2. 调用对应的parser抓取内容
3. 通过URL hash去重（与data/state.json对比）
4. 将新文章追加到本周周刊（checkbox格式）
5. 更新state.json

**抓取完成后自动过滤 + 翻译（v2.10升级）**：

**IMPORTANT**: 以下步骤由 Claude 自动执行，无需用户手动请求。

---

### 阶段1：智能过滤（v2.10新增）

**问题**：Hacker News等综合平台什么都抓，大量与用户兴趣无关的内容进入周刊。

**解决**：Claude读取后智能判断，删除不相关条目。

1. **读取本周周刊文件**
2. **判断每篇文章是否相关**：

   **保留**（与用户兴趣相关）：
   - AI/ML/LLM/Agent 相关
   - 编程/软件工程/开发者工具
   - 创业/产品/商业策略
   - 认知科学/学习方法/效率
   - 设计/创意/写作
   - 科技行业动态/人物

   **删除**（与用户兴趣无关）：
   - 政治新闻/选举
   - 体育赛事
   - 纯硬件评测（非AI芯片）
   - 交通/基建/铁路
   - 娱乐八卦
   - 地区性新闻（除非涉及科技政策）

3. **执行删除**：
   - 使用Edit工具删除不相关的整个条目
   - 包括标题、链接、时间、摘要四行
   - 示例：删除 "Caltrain shows why every region should be moving toward regional rail"

4. **报告过滤结果**：
   - 统计删除数量
   - 简要说明删除了哪些类别

---

### 阶段2：批量翻译

1. **读取本周周刊文件**：
   ```
   读取 output_dir/YYYY-第N周.md
   ```

2. **提取所有英文标题**：
   - 匹配格式：`- [ ] **标题**: English Title`
   - 收集所有需要翻译的条目

3. **批量翻译**：
   - 一次性翻译所有英文标题
   - 保持技术术语准确性：
     - Transformer、AGI、LLM、GPT → 保留原文
     - API、SDK、CLI → 保留原文
     - 专有名词（Claude、OpenAI）→ 保留原文
   - 格式：`English Title / 中文翻译`

4. **写回文件**：
   - 使用Edit工具批量替换
   - 每次处理一个条目，确保准确性
   - 示例：
     ```markdown
     # 翻译前
     - [ ] **标题**: The Illustrated Transformer

     # 翻译后
     - [ ] **标题**: The Illustrated Transformer / 图解Transformer
     ```

5. **报告完成**：
   - 统计翻译数量
   - 确认所有标题已更新

**如果是模式B（推荐选题）**：

```bash
cd ~/.claude/skills/daily-topic-selector/scripts
python3 recommend_topics.py
```

脚本会生成初步推荐到 `output_dir/recommendations.md`。

### 步骤2：LLM增强推荐（v2.2新增 - Claude自动执行）

**IMPORTANT**: 这一步由 Claude 自动执行，无需用户干预。

**执行条件**：
- 仅在"模式B（推荐选题）"时执行
- `recommend_topics.py` 成功生成推荐后

**执行流程**：

1. **读取原始推荐**：
   ```
   读取 output_dir/recommendations.md
   ```

2. **翻译所有英文标题**：
   - 使用 Claude 的语言理解能力
   - 保持技术术语准确性（如 Transformer 保留原文）
   - 格式：`英文标题 / 中文翻译`

3. **综合打分**（每篇文章）：
   - **兴趣匹配度** (0-5⭐)：与用户AI兴趣的相关度
   - **深度潜力** (0-5⭐)：内容的深度和洞察价值
   - **写作可行性** (0-5⭐)：素材是否充足、角度是否清晰
   - **总分** = (兴趣×0.4 + 深度×0.4 + 可行性×0.2)

4. **生成中文推荐理由**：
   - 为什么这个话题值得写
   - 能给读者带来什么价值
   - 现在写的时机为什么好

5. **提供写作大纲**（乔木风格）：
   - 开头：具体的问题或场景（不要抽象）
   - 核心观点：本质是什么，不是什么
   - 类比：用生活化的例子解释技术
   - 结尾：技术的价值在哪里

6. **输出增强版推荐**：
   ```
   写入 output_dir/recommendations_enhanced.md
   ```

**输出格式示例**：

```markdown
# 📊 今日选题推荐（智能翻译版）

> 🤖 基于AI智能过滤 + Claude翻译打分
> 📅 生成时间：2026-01-03
> 📈 综合评分 = 兴趣×0.4 + 深度×0.4 + 可行性×0.2

---

## 1. IQuest-Coder：开源代码模型的突破 ⭐⭐⭐⭐

**原标题**: IQuest-Coder: A new open-source code model beats Claude Sonnet 4.5 and GPT 5.1
**综合评分**: 4.2/5 ⭐⭐⭐⭐
- 兴趣匹配: ⭐⭐⭐⭐⭐ (AI模型)
- 深度潜力: ⭐⭐⭐⭐ (有技术报告)
- 写作可行性: ⭐⭐⭐⭐ (素材充足)

**为什么值得写**:
开源AI代码模型声称超越Claude和GPT，这是一个重大突破。读者关心的不是benchmark数字，而是"开源真的能超越闭源了吗？"这是一个绝佳的切入点。

**写作大纲**:
- **开头**: "你在用GitHub Copilot吗？如果我告诉你，有个开源模型比它更强，你会相信吗？"
- **核心观点**: 代码模型的竞争不是参数多少，而是理解程序员意图的能力
- **类比**: 就像翻译不是单词对单词，编程助手也不是代码对代码
- **结尾**: 开源的意义不在于免费，而在于可控和透明

**参考素材**:
- [技术报告PDF](https://github.com/IQuestLab/IQuest-Coder-V1/blob/main/papers/IQuest_Coder_Technical_Report.pdf)
- HN讨论区：查看社区反馈和质疑

---
```

### 步骤3：生成报告

**模式A**：
- 统计新文章数量
- 按来源分类列出标题
- 告知保存位置

**模式B**：
- 读取增强版推荐 `recommendations_enhanced.md`
- 向用户展示：
  - 翻译后的中文标题
  - 综合评分和星级
  - 推荐理由和写作大纲
  - 参考素材链接
- 提供下一步行动建议（选择某个话题开始写作）

---

## 自动化：每日自动运行 + 通知（v2.1）

**macOS使用launchd + macOS Notification Center**，每天早9点自动抓取并推送通知。

### ✅ 已自动配置（v2.1）

launchd任务已配置完成，无需手动设置。系统会：
1. **每天早上9点**自动运行抓取脚本
2. 通过**macOS通知中心**推送结果：
   - 📚 有新文章 → 显示数量 + 玻璃音效
   - 💤 无新文章 → 友好提示
   - ⚠️  出现错误 → 提醒查看日志

### 手动管理命令

```bash
# 查看任务状态
launchctl list | grep daily-topic

# 手动触发（测试通知）
launchctl start com.user.daily-topic-selector

# 重新加载配置（修改时间后）
launchctl unload ~/Library/LaunchAgents/com.user.daily-topic-selector.plist
launchctl load ~/Library/LaunchAgents/com.user.daily-topic-selector.plist

# 禁用自动运行
launchctl unload ~/Library/LaunchAgents/com.user.daily-topic-selector.plist
```

### 修改运行时间

编辑 `~/Library/LaunchAgents/com.user.daily-topic-selector.plist`，修改`Hour`和`Minute`：

```xml
<key>StartCalendarInterval</key>
<dict>
    <key>Hour</key>
    <integer>9</integer>  <!-- 改为你想要的小时（24小时制） -->
    <key>Minute</key>
    <integer>0</integer>  <!-- 改为你想要的分钟 -->
</dict>
```

修改后重新加载配置：
```bash
launchctl unload ~/Library/LaunchAgents/com.user.daily-topic-selector.plist
launchctl load ~/Library/LaunchAgents/com.user.daily-topic-selector.plist
```

### 查看运行日志

```bash
# 自动运行日志（包含抓取结果）
tail -50 ~/.claude/skills/daily-topic-selector/data/auto_run.log

# launchd系统日志
tail -20 ~/.claude/skills/daily-topic-selector/data/launchd.log

# 错误日志
tail -20 ~/.claude/skills/daily-topic-selector/data/launchd_error.log
```

---

## 文件结构

```
~/.claude/skills/daily-topic-selector/
├── VERSION                        # 2.2
├── SKILL.md                       # 本文件（使用手册）
├── CLAUDE.md                      # 架构文档（设计哲学）
├── README.md                      # 用户文档
├── metadata.json                  # Skill元数据
├── config/
│   ├── sources.json               # 内容源配置
│   ├── user_preferences.json      # 用户偏好配置（v2.0）
│   ├── paths.json                 # ✨ 输出路径配置（v2.2）
│   └── filters.json               # 过滤规则
├── scripts/
│   ├── fetch_updates.py           # 核心抓取脚本
│   ├── recommend_topics.py        # 智能推荐引擎（v2.0）
│   ├── auto_fetch_notify.sh       # 自动运行包装脚本（v2.1）
│   ├── generate_weekly_index.py   # 周刊索引生成器
│   ├── generate_starred_index.py  # 标星文章索引生成器
│   ├── list_articles.py           # 文章列表工具
│   ├── sync_status.py             # 状态同步工具
│   ├── parsers/                   # 解析器库
│   │   ├── importai.py            # [RSS] Import AI newsletter
│   │   ├── huggingface.py         # [HTML] Hugging Face Papers
│   │   ├── hackernews.py          # [聚合器] Hacker News
│   │   ├── tldrai.py              # [RSS] TLDR AI
│   │   ├── bensbites.py           # [RSS] Ben's Bites
│   │   ├── jamesclear.py          # [归档] James Clear 3-2-1
│   │   ├── waitbutwhy.py          # [博客] Wait But Why
│   │   └── producthunt.py         # [聚合器] Product Hunt
│   └── shared/
│       ├── web_utils.py           # 共享工具（curl wrapper）
│       └── path_utils.py          # ✨ 路径配置加载器（v2.2）
└── data/
    ├── state.json                 # URL去重状态（保留在技能目录）
    ├── auto_run.log               # 自动运行日志（v2.1）
    ├── launchd.log                # launchd标准输出（v2.1）
    └── launchd_error.log          # launchd错误输出（v2.1）

用户输出文件（v2.2 迁移到知识库）:
~/乔木新知识库/01.inbox/素材索引/
├── content_log.md                 # 历史素材库（按日期组织）
├── recommendations.md             # 最新推荐（v2.0生成）
├── 2025-第1周.md                 # 周刊索引
├── 2025-第2周.md
└── ⭐️收藏精选.md                # 收藏索引（跨周累积）
```

---

## 翻译周刊索引（v2.0最佳实践）

**场景**：`generate_weekly_index.py` 生成的周刊索引包含大量英文标题，需要添加中文翻译。

**✅ 推荐方式**：**直接用 Claude 的 LLM 能力批量翻译**

**理由**：
- 无需外部 API 调用
- 准确理解技术术语上下文
- 保持术语一致性（如 Transformer 保留原文，Vision Language Model 翻译为"视觉语言模型"）
- 处理速度快（批量 Edit 操作）

**操作流程**：
1. 用户请求："给周刊索引添加中文翻译"
2. Claude 读取文件（如 `素材索引/2025-第52周.md`）
3. 分批处理（每次30-50篇），用 Edit 工具直接修改
4. 格式：`### English Title / 中文翻译`

**示例**：
```markdown
### The Illustrated Transformer / 图解Transformer
### Nvidia buying AI chip startup Groq for about $20B in cash / 英伟达以约200亿美元现金收购AI芯片初创公司Groq
```

**❌ 不推荐**：
- 创建翻译脚本调用外部 API（过度工程）
- 批量调用翻译服务（成本高、质量差）

**设计哲学**：能用 LLM 直接解决的事，不要写脚本。简单、高效、零依赖。

---

## 配置说明

### sources.json字段

```json
{
  "id": "唯一标识",
  "name": "显示名称",
  "url": "抓取URL",
  "type": "类型（newsletter_archive/blog/aggregator）",
  "parser": "解析器名称",
  "enabled": true,
  "check_interval_hours": 24,
  "limit": 10,
  "last_checked": "ISO时间戳"
}
```

### 添加新的内容源

1. 在config/sources.json添加配置
2. 在scripts/parsers/创建对应的解析器.py
3. 解析器返回格式：
   ```python
   [
       {
           "url": "文章URL",
           "title": "标题",
           "summary": "摘要（可选）"
       }
   ]
   ```
4. 在fetch_updates.py的PARSERS字典中注册

---

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| 抓取失败 | 检查网络连接，curl能否访问目标网站 |
| 解析失败 | 网站结构可能变化，需要更新解析器的正则表达式 |
| 没有新文章 | 可能目标网站没有更新，或已经抓取过 |
| cron不执行 | 检查launchctl状态，查看error日志 |
| state.json过大 | 定期清理旧记录（保留最近90天即可） |

---

## 使用示例

### 示例1：每日检查

```
用户：检查今天的更新

Claude：
[执行fetch_updates.py]

✅ 发现 5 篇新文章，已保存到素材库。

主要内容：
- James Clear发布了新一期3-2-1
- HN有个关于AI代理的热门讨论
- Product Hunt昨天上线了一个新的AI工具
```

### 示例2：请求选题

```
用户：今天值得写什么？

Claude：
[读取content_log.md最近内容]

💡 推荐3个选题：

1. **AI代理的实用困境**
   - HN热门讨论 + James Clear的快速恢复理论
   - 切入角度：AI不完美，但恢复能力很重要

2. **Product Hunt的产品哲学**
   - 分析昨天的top产品设计
   - 切入角度：简单 vs 功能丰富

3. **深度工作的现代挑战**
   - 结合Wait But Why的长文
   - 切入角度：信息过载时代如何保持专注
```

---

## 版本历史

- **v1.0** (2025-12-24) - 初始版本
  - 支持5个内容源
  - URL去重
  - 选题推荐逻辑
  - macOS launchd定时任务
